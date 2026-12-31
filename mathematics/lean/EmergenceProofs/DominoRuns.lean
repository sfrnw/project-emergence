/-
A pair of live dots that runs straight on under a reversible counting rule.
Lean 4 kernel verification (core library only).
Companion prose proof: mathematics/proofs/domino_runs_on_square_surfaces.md

Two dots are close if they are linked, or if they are distinct and share at least two neighbors.
The rule is  next v = F (now v) (number of live close dots) XOR previous v.
-/
import EmergenceProofs.SecondOrderTravelers

namespace Emergence.DominoRuns

open Emergence.SecondOrderTravelers

/-! ## Rules that count over a list of influencing vertices -/

/-- The reaction of a rule that counts live vertices in the list `N v`. -/
def countingOver {V : Type} (N : V → List V) (F : Bool → Nat → Bool) (q : V → Bool) (v : V) : Bool :=
  F (q v) ((N v).countP q)

/-- What the argument needs from the table `F`. -/
structure DominoTable (F : Bool → Nat → Bool) : Prop where
  dead0 : F false 0 = false
  dead1 : F false 1 = false
  dead2 : F false 2 = true
  live0 : F true 0 = false
  live1 : F true 1 = false

/-- The registered table: a dead dot reacts at 2, 3, 5, 6 or 7 live close dots, a live dot never. -/
def table23567 (live : Bool) (c : Nat) : Bool :=
  !live && (c == 2 || c == 3 || c == 5 || c == 6 || c == 7)

theorem table23567_ok : DominoTable table23567 := by
  constructor <;> rfl

variable {V : Type} [DecidableEq V]

/-- The configuration with exactly the live dots `a` and `b`. -/
def pair (a b : V) : V → Bool := fun v => decide (v = a ∨ v = b)

theorem countP_pair (a b : V) (hab : a ≠ b) : ∀ L : List V, L.Nodup →
    L.countP (pair a b) = (if a ∈ L then 1 else 0) + (if b ∈ L then 1 else 0)
  | [], _ => by simp
  | c :: L, hn => by
    rw [List.nodup_cons] at hn
    have ih := countP_pair a b hab L hn.2
    by_cases hca : c = a
    · subst hca
      have hb : b ≠ c := fun h => hab h.symm
      rw [List.countP_cons_of_pos (by simp [pair]), ih]
      simp [hn.1, hb, Nat.add_comm]
    · by_cases hcb : c = b
      · subst hcb
        rw [List.countP_cons_of_pos (by simp [pair]), ih]
        have : a ≠ c := hab
        simp [hn.1, this]
      · rw [List.countP_cons_of_neg (by simp [pair, hca, hcb]), ih]
        have h1 : a ≠ c := fun h => hca h.symm
        have h2 : b ≠ c := fun h => hcb h.symm
        simp [h1, h2]

/-- The reaction to a pair is a birth exactly at the dots influenced by both of its members. -/
theorem reaction_pair (N : V → List V) (hN : ∀ v, (N v).Nodup) (hirr : ∀ v, v ∉ N v)
    (F : Bool → Nat → Bool) (hF : DominoTable F) (a b : V) (hab : a ≠ b) (v : V) :
    countingOver N F (pair a b) v = decide (a ∈ N v ∧ b ∈ N v) := by
  unfold countingOver
  rw [countP_pair a b hab _ (hN v)]
  by_cases hva : v = a
  · subst hva
    have : pair v b v = true := by simp [pair]
    rw [this]
    by_cases hb : b ∈ N v <;> simp [hirr v, hb, hF.live0, hF.live1]
  · by_cases hvb : v = b
    · subst hvb
      have : pair a v v = true := by simp [pair]
      rw [this]
      by_cases ha : a ∈ N v <;> simp [hirr v, ha, hF.live0, hF.live1]
    · have : pair a b v = false := by simp [pair, hva, hvb]
      rw [this]
      by_cases ha : a ∈ N v <;> by_cases hb : b ∈ N v <;>
        simp [ha, hb, hF.dead0, hF.dead1, hF.dead2]

/-- **The exact local criterion.** A pair moves from `{a, b}` to `{a⁺, b⁺}` in one tick, given that
it came from `{a⁻, b⁻}`, if and only if the dots influenced by both `a` and `b` are exactly those
in one of the pairs `{a⁻, b⁻}` and `{a⁺, b⁺}` but not in both. -/
theorem pair_step_iff (N : V → List V) (hN : ∀ v, (N v).Nodup) (hirr : ∀ v, v ∉ N v)
    (F : Bool → Nat → Bool) (hF : DominoTable F) (am bm a b ap bp : V) (hab : a ≠ b) :
    step (countingOver N F) ⟨pair am bm, pair a b⟩ = ⟨pair a b, pair ap bp⟩ ↔
      ∀ v, (a ∈ N v ∧ b ∈ N v) ↔ ¬ ((v = am ∨ v = bm) ↔ (v = ap ∨ v = bp)) := by
  simp only [step, State.mk.injEq, true_and, funext_iff]
  refine forall_congr' fun v => ?_
  rw [reaction_pair N hN hirr F hF a b hab v]
  simp only [pair]
  by_cases h1 : a ∈ N v ∧ b ∈ N v <;> by_cases h2 : v = am ∨ v = bm <;>
    by_cases h3 : v = ap ∨ v = bp <;> simp [h1, h2, h3]

/-- The two paths `a` and `b` form a corridor: at every tick the dots influenced by both members of
the present pair are the previous and the next pair, and these two pairs are disjoint. -/
def Corridor (N : V → List V) (a b : Nat → V) : Prop :=
  ∀ t, a (t + 1) ≠ b (t + 1) ∧
    (∀ v, (a (t + 1) ∈ N v ∧ b (t + 1) ∈ N v) ↔
      ((v = a t ∨ v = b t) ∨ (v = a (t + 2) ∨ v = b (t + 2)))) ∧
    (∀ v, ¬ ((v = a t ∨ v = b t) ∧ (v = a (t + 2) ∨ v = b (t + 2))))

/-- **A domino runs along every corridor**, one link per tick and forever. -/
theorem domino_runs_in_corridor (N : V → List V) (hN : ∀ v, (N v).Nodup) (hirr : ∀ v, v ∉ N v)
    (F : Bool → Nat → Bool) (hF : DominoTable F) (a b : Nat → V) (hc : Corridor N a b) :
    ∀ t, run (countingOver N F) ⟨pair (a 0) (b 0), pair (a 1) (b 1)⟩ t =
      ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩
  | 0 => rfl
  | t + 1 => by
    show step _ (run _ _ t) = _
    rw [domino_runs_in_corridor N hN hirr F hF a b hc t]
    obtain ⟨hne, hboth, hdis⟩ := hc t
    rw [pair_step_iff N hN hirr F hF _ _ _ _ _ _ hne]
    intro v
    rw [hboth v]
    have := hdis v
    constructor
    · intro h h'
      cases h with
      | inl h => exact this ⟨h, h'.mp h⟩
      | inr h => exact this ⟨h'.mpr h, h⟩
    · intro h
      by_cases h1 : v = a t ∨ v = b t
      · exact Or.inl h1
      · by_cases h2 : v = a (t + 2) ∨ v = b (t + 2)
        · exact Or.inr h2
        · exact absurd (iff_of_false h1 h2) h

/-! ## The infinite grid with eight surrounding dots -/

/-- The eight cells around a cell. -/
def moore (v : Int × Int) : List (Int × Int) :=
  [(v.1 + 1, v.2), (v.1 - 1, v.2), (v.1, v.2 + 1), (v.1, v.2 - 1),
   (v.1 + 1, v.2 + 1), (v.1 + 1, v.2 - 1), (v.1 - 1, v.2 + 1), (v.1 - 1, v.2 - 1)]

theorem mem_moore (a b c d : Int) : ((a, b) : Int × Int) ∈ moore (c, d) ↔
    a ≤ c + 1 ∧ c ≤ a + 1 ∧ b ≤ d + 1 ∧ d ≤ b + 1 ∧ ¬ (a = c ∧ b = d) := by
  simp only [moore, List.mem_cons, Prod.mk.injEq, List.not_mem_nil, or_false]
  constructor
  · rintro (h | h | h | h | h | h | h | h) <;> obtain ⟨h1, h2⟩ := h <;> subst h1 <;> subst h2 <;>
      omega
  · rintro ⟨h1, h2, h3, h4, h5⟩
    have ha : a = c ∨ a = c + 1 ∨ a = c - 1 := by omega
    have hb : b = d ∨ b = d + 1 ∨ b = d - 1 := by omega
    rcases ha with ha | ha | ha <;> rcases hb with hb | hb | hb <;> subst ha <;> subst hb <;>
      simp at h5 ⊢

theorem moore_nodup (v : Int × Int) : (moore v).Nodup := by
  simp only [moore, List.nodup_cons, List.mem_cons, Prod.mk.injEq, List.not_mem_nil,
    List.nodup_nil, or_false, not_or, not_and, not_false_eq_true, and_true]
  omega

theorem moore_irrefl (v : Int × Int) : v ∉ moore v := by
  obtain ⟨c, d⟩ := v
  rw [mem_moore]
  omega

/-- **The domino on the square grid.** Let `(dx, dy)` be a unit step and `(fx, fy)` a unit step
across it. The pair `{p, p + f}`, preceded by the pair one step behind, moves by `(dx, dy)` in every
tick, forever. -/
theorem grid_domino_runs (F : Bool → Nat → Bool) (hF : DominoTable F) (x y dx dy fx fy : Int)
    (hd : ((dx = 1 ∨ dx = -1) ∧ dy = 0 ∧ fx = 0 ∧ (fy = 1 ∨ fy = -1)) ∨
          (dx = 0 ∧ (dy = 1 ∨ dy = -1) ∧ (fx = 1 ∨ fx = -1) ∧ fy = 0)) (t : Nat) :
    run (countingOver moore F)
      ⟨pair (x, y) (x + fx, y + fy), pair (x + dx, y + dy) (x + dx + fx, y + dy + fy)⟩ t =
      ⟨pair (x + t * dx, y + t * dy) (x + t * dx + fx, y + t * dy + fy),
       pair (x + (t + 1) * dx, y + (t + 1) * dy) (x + (t + 1) * dx + fx, y + (t + 1) * dy + fy)⟩ := by
  have hc : Corridor moore (fun t : Nat => (x + t * dx, y + t * dy))
      (fun t : Nat => (x + t * dx + fx, y + t * dy + fy)) := by
    intro t
    have e1 : ((t + 1 : Nat) : Int) * dx = t * dx + dx := by rw [Int.natCast_add]; grind
    have e2 : ((t + 1 : Nat) : Int) * dy = t * dy + dy := by rw [Int.natCast_add]; grind
    have e3 : ((t + 2 : Nat) : Int) * dx = t * dx + dx + dx := by rw [Int.natCast_add]; grind
    have e4 : ((t + 2 : Nat) : Int) * dy = t * dy + dy + dy := by rw [Int.natCast_add]; grind
    simp only [e1, e2, e3, e4]
    generalize (t : Int) * dx = p
    generalize (t : Int) * dy = q
    clear e1 e2 e3 e4
    rcases hd with ⟨h1 | h1, h2, h3, h4 | h4⟩ | ⟨h1, h2 | h2, h3 | h3, h4⟩ <;>
      subst h1 <;> subst h2 <;> subst h3 <;> subst h4 <;>
      refine ⟨by simp only [ne_eq, Prod.mk.injEq]; omega, fun ⟨u, v⟩ => ⟨fun h => ?_, fun h => ?_⟩,
        fun ⟨u, v⟩ h => ?_⟩ <;>
      simp only [mem_moore, Prod.mk.injEq] at h ⊢
    all_goals first
      | (rcases h with (h | h) | (h | h) <;> obtain ⟨h1, h2⟩ := h <;> subst h1 <;> subst h2 <;>
          constructor <;> omega)
      | (obtain ⟨h1 | h1, h2 | h2⟩ := h <;> omega)
      | omega
  have := domino_runs_in_corridor moore moore_nodup moore_irrefl F hF _ _ hc t
  simpa using this

/-! ## Closeness read off from the links of a graph -/

/-- Number of common neighbors. -/
def shared (G : Graph V) (u v : V) : Nat := (G.nbr u).countP (fun w => decide (w ∈ G.nbr v))

/-- Linked, or distinct with at least two common neighbors. -/
def Close (G : Graph V) (u v : V) : Prop := u ≠ v ∧ (u ∈ G.nbr v ∨ 2 ≤ shared G u v)

instance (G : Graph V) (u v : V) : Decidable (Close G u v) := by
  unfold Close
  infer_instance

/-- Drop repetitions. -/
def uniq : List V → List V
  | [] => []
  | a :: L => if a ∈ L then uniq L else a :: uniq L

theorem mem_uniq (v : V) : ∀ L : List V, v ∈ uniq L ↔ v ∈ L
  | [] => Iff.rfl
  | a :: L => by
    have ih := mem_uniq v L
    by_cases h : a ∈ L
    · simp only [uniq, h, ite_true, ih, List.mem_cons]
      constructor
      · exact Or.inr
      · rintro (h' | h')
        · exact h' ▸ h
        · exact h'
    · simp only [uniq, h, ite_false, List.mem_cons, ih]

theorem uniq_nodup : ∀ L : List V, (uniq L).Nodup
  | [] => List.nodup_nil
  | a :: L => by
    by_cases h : a ∈ L
    · simp only [uniq, h, ite_true]
      exact uniq_nodup L
    · have e : uniq (a :: L) = a :: uniq L := by simp [uniq, h]
      rw [e, List.nodup_cons, mem_uniq]
      exact ⟨h, uniq_nodup L⟩

/-- All dots close to `v`. Every one of them is at most two links away. -/
def closeList (G : Graph V) (v : V) : List V :=
  uniq ((G.nbr v ++ (G.nbr v).flatMap G.nbr).filter fun u => decide (Close G u v))

theorem shared_pos_iff (G : Graph V) (u v : V) :
    0 < shared G u v ↔ ∃ w, w ∈ G.nbr u ∧ w ∈ G.nbr v := by
  unfold shared
  rw [List.countP_pos_iff]
  simp

theorem mem_closeList (G : Graph V) (u v : V) : u ∈ closeList G v ↔ Close G u v := by
  unfold closeList
  rw [mem_uniq, List.mem_filter]
  constructor
  · intro h
    simpa using h.2
  · intro h
    refine ⟨?_, by simpa using h⟩
    cases h.2 with
    | inl hl => exact List.mem_append_left _ hl
    | inr hs =>
      obtain ⟨w, hwu, hwv⟩ := (shared_pos_iff G u v).mp (by omega)
      exact List.mem_append_right _ (List.mem_flatMap.mpr ⟨w, hwv, G.symm w u hwu⟩)

theorem closeList_nodup (G : Graph V) (v : V) : (closeList G v).Nodup := uniq_nodup _

theorem closeList_irrefl (G : Graph V) (v : V) : v ∉ closeList G v := by
  rw [mem_closeList]
  exact fun h => h.1 rfl

/-- Two different common neighbors witness closeness. -/
theorem two_le_shared (G : Graph V) (u v p q : V) (hpq : p ≠ q)
    (h1 : p ∈ G.nbr u) (h2 : p ∈ G.nbr v) (h3 : q ∈ G.nbr u) (h4 : q ∈ G.nbr v) :
    2 ≤ shared G u v := by
  have key : ∀ L : List V, p ∈ L → q ∈ L → 2 ≤ L.countP (fun w => decide (w ∈ G.nbr v)) := by
    intro L
    induction L with
    | nil => intro h; cases h
    | cons a L ih =>
      intro hp hq
      rw [List.countP_cons]
      have one : ∀ z, z ∈ L → z ∈ G.nbr v → 1 ≤ L.countP (fun w => decide (w ∈ G.nbr v)) := by
        intro z hz hzv
        exact List.countP_pos_iff.mpr ⟨z, hz, by simpa using hzv⟩
      cases hp with
      | head =>
        cases hq with
        | head => exact absurd rfl hpq
        | tail _ hq => have := one q hq h4; simp only [h2, decide_true, ite_true]; omega
      | tail _ hp =>
        cases hq with
        | head => have := one p hp h2; simp only [h4, decide_true, ite_true]; omega
        | tail _ hq => have := ih hp hq; omega
  exact key _ h1 h3

/-- If two vertices share two neighbors, one of these differs from any given vertex. -/
theorem exists_other_shared (G : Graph V) (u v p : V) (h : 2 ≤ shared G u v) :
    ∃ q, q ≠ p ∧ q ∈ G.nbr u ∧ q ∈ G.nbr v := by
  apply Classical.byContradiction
  intro hno
  have honly : ∀ q, q ∈ G.nbr u → q ∈ G.nbr v → q = p := by
    intro q h1 h2
    apply Classical.byContradiction
    intro hq
    exact hno ⟨q, hq, h1, h2⟩
  have key : ∀ L : List V, L.Nodup → (∀ q, q ∈ L → q ∈ G.nbr v → q = p) →
      L.countP (fun w => decide (w ∈ G.nbr v)) ≤ 1 := by
    intro L
    induction L with
    | nil => intro _ _; simp
    | cons a L ih =>
      intro hn hL
      rw [List.nodup_cons] at hn
      have hrest := ih hn.2 (fun q hq => hL q (List.mem_cons_of_mem _ hq))
      by_cases ha : a ∈ G.nbr v
      · have hap := hL a List.mem_cons_self ha
        have : L.countP (fun w => decide (w ∈ G.nbr v)) = 0 := by
          rw [List.countP_eq_zero]
          intro q hq hqv
          have := hL q (List.mem_cons_of_mem _ hq) (by simpa using hqv)
          exact hn.1 (hap ▸ this ▸ hq)
        rw [List.countP_cons, this]
        simp [ha]
      · rw [List.countP_cons_of_neg (by simpa using ha)]
        exact hrest
  have := key _ (G.nodup u) honly
  unfold shared at h
  omega

/-! ## Links that lie in exactly two squares -/

/-- `a b d c` is a four-cycle: `a–b`, `a–c`, `b–d`, `c–d` are links, `c ≠ b` and `d ≠ a`. -/
structure Square (G : Graph V) (a b c d : V) : Prop where
  ab : b ∈ G.nbr a
  ac : c ∈ G.nbr a
  bd : d ∈ G.nbr b
  cd : d ∈ G.nbr c
  cb : c ≠ b
  da : d ≠ a

/-- **The local hypothesis.** The link `a–b` lies in exactly two squares, one behind and one ahead.
They share nothing but this link. No dot is linked to both ends, and no dot off the link shares
two neighbors with each end. -/
structure GridLike (G : Graph V) (am bm a b ap bp : V) : Prop where
  behind : Square G a b am bm
  ahead : Square G a b ap bp
  sideA : am ≠ ap
  sideB : bm ≠ bp
  only : ∀ c d, Square G a b c d → (c = am ∧ d = bm) ∨ (c = ap ∧ d = bp)
  noTriangle : ∀ v, ¬ (v ∈ G.nbr a ∧ v ∈ G.nbr b)
  noFar : ∀ v, v ∉ G.nbr a → v ∉ G.nbr b → ¬ (2 ≤ shared G a v ∧ 2 ≤ shared G b v)

theorem close_both_iff (G : Graph V) (am bm a b ap bp : V) (h : GridLike G am bm a b ap bp) (v : V) :
    (a ∈ closeList G v ∧ b ∈ closeList G v) ↔
      ((v = am ∨ v = bm) ∨ (v = ap ∨ v = bp)) := by
  rw [mem_closeList, mem_closeList]
  constructor
  · rintro ⟨⟨hav, ha⟩, hbv, hb⟩
    by_cases hva : v ∈ G.nbr a
    · -- v is linked to a, hence not to b, so it closes a square with the link
      have hvb : v ∉ G.nbr b := fun h' => h.noTriangle v ⟨hva, h'⟩
      have hs : 2 ≤ shared G b v := hb.resolve_left (fun h' => hvb (G.symm b v h'))
      obtain ⟨w, hwa, hwb, hwv⟩ := exists_other_shared G b v a hs
      have sq : Square G a b v w := ⟨h.behind.ab, hva, hwb, hwv, fun e => hbv e.symm, hwa⟩
      rcases h.only v w sq with ⟨e, _⟩ | ⟨e, _⟩
      · exact Or.inl (Or.inl e)
      · exact Or.inr (Or.inl e)
    · by_cases hvb : v ∈ G.nbr b
      · have hs : 2 ≤ shared G a v := ha.resolve_left (fun h' => hva (G.symm a v h'))
        obtain ⟨w, hwb, hwa, hwv⟩ := exists_other_shared G a v b hs
        have sq : Square G a b w v :=
          ⟨h.behind.ab, hwa, hvb, G.symm w v hwv, hwb, fun e => hav e.symm⟩
        rcases h.only w v sq with ⟨_, e⟩ | ⟨_, e⟩
        · exact Or.inl (Or.inr e)
        · exact Or.inr (Or.inr e)
      · have h1 : 2 ≤ shared G a v := ha.resolve_left (fun h' => hva (G.symm a v h'))
        have h2 : 2 ≤ shared G b v := hb.resolve_left (fun h' => hvb (G.symm b v h'))
        exact absurd ⟨h1, h2⟩ (h.noFar v hva hvb)
  · have corner : ∀ c d, Square G a b c d →
        (Close G a c ∧ Close G b c) ∧ (Close G a d ∧ Close G b d) := by
      intro c d sq
      have hba : a ∈ G.nbr b := G.symm b a sq.ab
      have hca : a ∈ G.nbr c := G.symm c a sq.ac
      have hdb : b ∈ G.nbr d := G.symm d b sq.bd
      have hdc : c ∈ G.nbr d := G.symm d c sq.cd
      refine ⟨⟨⟨?_, Or.inl hca⟩, ⟨fun e => sq.cb e.symm, Or.inr ?_⟩⟩,
        ⟨⟨fun e => sq.da e.symm, Or.inr ?_⟩, ⟨?_, Or.inl hdb⟩⟩⟩
      · intro e
        exact G.loopless c (e ▸ hca)
      · exact two_le_shared G b c a d (fun e => sq.da e.symm) hba hca sq.bd sq.cd
      · exact two_le_shared G a d b c (fun e => sq.cb e.symm) sq.ab hdb sq.ac hdc
      · intro e
        exact G.loopless d (e ▸ hdb)
    rintro ((e | e) | (e | e)) <;> subst e
    · exact (corner _ _ h.behind).1
    · exact (corner _ _ h.behind).2
    · exact (corner _ _ h.ahead).1
    · exact (corner _ _ h.ahead).2

theorem gridlike_disjoint (G : Graph V) (am bm a b ap bp : V) (h : GridLike G am bm a b ap bp) (v : V) :
    ¬ ((v = am ∨ v = bm) ∧ (v = ap ∨ v = bp)) := by
  rintro ⟨h1 | h1, h2 | h2⟩
  · exact h.sideA (h1.symm.trans h2)
  · exact h.noTriangle v ⟨h1 ▸ h.behind.ac, h2 ▸ h.ahead.bd⟩
  · exact h.noTriangle v ⟨h2 ▸ h.ahead.ac, h1 ▸ h.behind.bd⟩
  · exact h.sideB (h1.symm.trans h2)

/-- **The domino on any graph that looks like the grid along its path.** -/
theorem domino_runs_along_path (G : Graph V) (F : Bool → Nat → Bool) (hF : DominoTable F)
    (a b : Nat → V)
    (h : ∀ t, GridLike G (a t) (b t) (a (t + 1)) (b (t + 1)) (a (t + 2)) (b (t + 2))) (t : Nat) :
    run (countingOver (closeList G) F) ⟨pair (a 0) (b 0), pair (a 1) (b 1)⟩ t =
      ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩ := by
  apply domino_runs_in_corridor _ (closeList_nodup G) (closeList_irrefl G) F hF
  intro t
  refine ⟨?_, close_both_iff G _ _ _ _ _ _ (h t), gridlike_disjoint G _ _ _ _ _ _ (h t)⟩
  intro e
  have := (h t).behind.ab
  rw [e] at this
  exact G.loopless _ this

/-! ## Bipartite sheets -/

/-- Every link lies in exactly two squares, and these share only the link. -/
def TwoSquaresPerLink (G : Graph V) : Prop :=
  ∀ a b, b ∈ G.nbr a → ∃ c d c' d', Square G a b c d ∧ Square G a b c' d' ∧ c ≠ c' ∧ d ≠ d' ∧
    ∀ x y, Square G a b x y → (x = c ∧ y = d) ∨ (x = c' ∧ y = d')

/-- The two ends of every link have different colors. -/
def Bipartite (G : Graph V) : Prop :=
  ∃ color : V → Bool, ∀ u v, u ∈ G.nbr v → color u ≠ color v

theorem gridlike_of_bipartite (G : Graph V) (hB : Bipartite G) (am bm a b ap bp : V)
    (h1 : Square G a b am bm) (h2 : Square G a b ap bp) (hA : am ≠ ap) (hB' : bm ≠ bp)
    (ho : ∀ c d, Square G a b c d → (c = am ∧ d = bm) ∨ (c = ap ∧ d = bp)) :
    GridLike G am bm a b ap bp := by
  obtain ⟨color, hc⟩ := hB
  have hab := hc b a h1.ab
  refine ⟨h1, h2, hA, hB', ho, ?_, ?_⟩
  · rintro v ⟨hva, hvb⟩
    have e1 := hc v a hva
    have e2 := hc v b hvb
    revert hab e1 e2
    cases color v <;> cases color a <;> cases color b <;> simp
  · rintro v _ _ ⟨s1, s2⟩
    obtain ⟨p, hpa, hpv⟩ := (shared_pos_iff G a v).mp (by omega)
    obtain ⟨q, hqb, hqv⟩ := (shared_pos_iff G b v).mp (by omega)
    have e1 := hc p a hpa
    have e2 := hc p v hpv
    have e3 := hc q b hqb
    have e4 := hc q v hqv
    revert hab e1 e2 e3 e4
    cases color v <;> cases color a <;> cases color b <;> cases color p <;> cases color q <;> simp

theorem next_square (G : Graph V) (hB : Bipartite G) (hS : TwoSquaresPerLink G) (am bm a b : V)
    (sq : Square G a b am bm) : ∃ ap bp, GridLike G am bm a b ap bp := by
  obtain ⟨c, d, c', d', s1, s2, hcc, hdd, ho⟩ := hS a b sq.ab
  rcases ho am bm sq with ⟨e1, e2⟩ | ⟨e1, e2⟩
  · subst e1; subst e2
    exact ⟨c', d', gridlike_of_bipartite G hB _ _ _ _ _ _ s1 s2 hcc hdd ho⟩
  · subst e1; subst e2
    exact ⟨c, d, gridlike_of_bipartite G hB _ _ _ _ _ _ s2 s1 (fun e => hcc e.symm)
      (fun e => hdd e.symm) (fun x y s => (ho x y s).symm)⟩

/-- The square ahead of a gridlike link, seen from its far side. -/
theorem square_advance (G : Graph V) (am bm a b ap bp : V) (h : GridLike G am bm a b ap bp) :
    Square G ap bp a b := by
  have s := h.ahead
  exact ⟨s.cd, G.symm ap a s.ac, G.symm bp b s.bd, s.ab, fun e => s.da e.symm, fun e => s.cb e.symm⟩

/-- **Every domino on every bipartite sheet runs forever.** Let every link of a bipartite graph lie
in exactly two squares that share only this link. Any square `a₀ b₀ b₁ a₁` starts a domino that moves
by one link per tick for all time, along two paths `a` and `b` that pass from square to square. -/
theorem every_domino_runs_forever (G : Graph V) (hB : Bipartite G) (hS : TwoSquaresPerLink G)
    (F : Bool → Nat → Bool) (hF : DominoTable F) (a₀ b₀ a₁ b₁ : V) (sq : Square G a₁ b₁ a₀ b₀) :
    ∃ a b : Nat → V, a 0 = a₀ ∧ b 0 = b₀ ∧ a 1 = a₁ ∧ b 1 = b₁ ∧
      (∀ t, GridLike G (a t) (b t) (a (t + 1)) (b (t + 1)) (a (t + 2)) (b (t + 2))) ∧
      ∀ t, run (countingOver (closeList G) F) ⟨pair a₀ b₀, pair a₁ b₁⟩ t =
        ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩ := by
  -- A walker remembers the last two pairs together with the square between them.
  let W := { p : (V × V) × (V × V) // Square G p.2.1 p.2.2 p.1.1 p.1.2 }
  have adv : ∀ w : W, ∃ w' : W, w'.1.1 = w.1.2 ∧
      GridLike G w.1.1.1 w.1.1.2 w.1.2.1 w.1.2.2 w'.1.2.1 w'.1.2.2 := by
    intro w
    obtain ⟨ap, bp, h⟩ := next_square G hB hS _ _ _ _ w.2
    exact ⟨⟨(w.1.2, (ap, bp)), square_advance G _ _ _ _ _ _ h⟩, rfl, h⟩
  let next : W → W := fun w => Classical.choose (adv w)
  have hnext : ∀ w, (next w).1.1 = w.1.2 ∧
      GridLike G w.1.1.1 w.1.1.2 w.1.2.1 w.1.2.2 (next w).1.2.1 (next w).1.2.2 :=
    fun w => Classical.choose_spec (adv w)
  let path : Nat → W := fun t => Nat.rec ⟨((a₀, b₀), (a₁, b₁)), sq⟩ (fun _ w => next w) t
  have hpath : ∀ t, path (t + 1) = next (path t) := fun _ => rfl
  let a : Nat → V := fun t => (path t).1.1.1
  let b : Nat → V := fun t => (path t).1.1.2
  have link : ∀ t, (path t).1.2 = (path (t + 1)).1.1 := fun t => by
    rw [hpath, (hnext (path t)).1]
  have grid : ∀ t, GridLike G (a t) (b t) (a (t + 1)) (b (t + 1)) (a (t + 2)) (b (t + 2)) := by
    intro t
    have h := (hnext (path t)).2
    rw [← hpath, link t, link (t + 1)] at h
    exact h
  have start : a 1 = a₁ ∧ b 1 = b₁ := by
    have := link 0
    exact ⟨(congrArg Prod.fst this).symm, (congrArg Prod.snd this).symm⟩
  refine ⟨a, b, rfl, rfl, start.1, start.2, grid, ?_⟩
  intro t
  have := domino_runs_along_path G F hF a b grid t
  rw [start.1, start.2] at this
  exact this

/-! ## The surface test at a vertex -/

/-- The test for a closed square surface, read off at every vertex `u`. Two different neighbors of `u`
have at most one common neighbor besides `u`, and every neighbor of `u` has exactly two partners
among the other neighbors of `u` with which it has such a common neighbor. On a graph with four links
at every vertex this says that the links of `u` close up to one ring of four squares. -/
def RingTest (G : Graph V) : Prop :=
  (∀ u v w p q, v ∈ G.nbr u → w ∈ G.nbr u → v ≠ w → p ≠ u → q ≠ u →
    p ∈ G.nbr v → p ∈ G.nbr w → q ∈ G.nbr v → q ∈ G.nbr w → p = q) ∧
  (∀ u v, v ∈ G.nbr u → ∃ w w', w ≠ w' ∧
    ∀ z, (z = w ∨ z = w') ↔ (z ∈ G.nbr u ∧ z ≠ v ∧ ∃ p, p ≠ u ∧ p ∈ G.nbr v ∧ p ∈ G.nbr z))

omit [DecidableEq V] in
theorem two_squares_of_ring_test (G : Graph V) (h : RingTest G) : TwoSquaresPerLink G := by
  obtain ⟨huniq, htwo⟩ := h
  intro a b hab
  obtain ⟨c, c', hcc, hiff⟩ := htwo a b hab
  obtain ⟨hca, hcb, d, hda, hdb, hdc⟩ := (hiff c).mp (Or.inl rfl)
  obtain ⟨hca', hcb', d', hda', hdb', hdc'⟩ := (hiff c').mp (Or.inr rfl)
  refine ⟨c, d, c', d', ⟨hab, hca, hdb, hdc, hcb, hda⟩, ⟨hab, hca', hdb', hdc', hcb', hda'⟩, hcc, ?_, ?_⟩
  · intro e
    subst e
    -- seen from b, the neighbors a and d would have two further common neighbors
    exact hcc (huniq b a d c c' (G.symm b a hab) hdb (fun e => hda e.symm) hcb hcb'
      hca (G.symm d c hdc) hca' (G.symm d c' hdc'))
  · intro x y s
    rcases (hiff x).mpr ⟨s.ac, s.cb, y, s.da, s.bd, s.cd⟩ with e | e
    · subst e
      exact Or.inl ⟨rfl, huniq a b x y d hab s.ac (fun e => s.cb e.symm) s.da hda s.bd s.cd hdb hdc⟩
    · subst e
      exact Or.inr ⟨rfl, huniq a b x y d' hab s.ac (fun e => s.cb e.symm) s.da hda' s.bd s.cd hdb' hdc'⟩

/-- **Self-wired sheets.** On every bipartite graph that passes the ring test at each vertex,
every domino runs forever. No coordinates enter. -/
theorem dominoes_run_on_ring_tested_sheets (G : Graph V) (hB : Bipartite G) (hR : RingTest G)
    (F : Bool → Nat → Bool) (hF : DominoTable F) (a₀ b₀ a₁ b₁ : V) (sq : Square G a₁ b₁ a₀ b₀) :
    ∃ a b : Nat → V, a 0 = a₀ ∧ b 0 = b₀ ∧ a 1 = a₁ ∧ b 1 = b₁ ∧
      (∀ t, Square G (a (t + 1)) (b (t + 1)) (a t) (b t)) ∧
      ∀ t, run (countingOver (closeList G) F) ⟨pair a₀ b₀, pair a₁ b₁⟩ t =
        ⟨pair (a t) (b t), pair (a (t + 1)) (b (t + 1))⟩ := by
  obtain ⟨a, b, h1, h2, h3, h4, h5, h6⟩ :=
    every_domino_runs_forever G hB (two_squares_of_ring_test G hR) F hF a₀ b₀ a₁ b₁ sq
  exact ⟨a, b, h1, h2, h3, h4, fun t => (h5 t).behind, h6⟩

/-! ## The infinite grid satisfies all hypotheses -/

theorem grid_bipartite : Bipartite grid := by
  refine ⟨fun v => decide ((v.1 + v.2) % 2 = 0), ?_⟩
  intro ⟨a, b⟩ ⟨c, d⟩ h
  rw [mem_grid_nbr] at h
  simp only [ne_eq, decide_eq_decide]
  omega

/-- The fourth corner of a square on the grid. -/
theorem grid_fourth_corner (u1 u2 v1 v2 w1 w2 p1 p2 : Int)
    (hv : (v1, v2) ∈ grid.nbr (u1, u2)) (hw : (w1, w2) ∈ grid.nbr (u1, u2))
    (hvw : ¬ (v1 = w1 ∧ v2 = w2)) (hp : ¬ (p1 = u1 ∧ p2 = u2))
    (h1 : (p1, p2) ∈ grid.nbr (v1, v2)) (h2 : (p1, p2) ∈ grid.nbr (w1, w2)) :
    p1 = v1 + w1 - u1 ∧ p2 = v2 + w2 - u2 := by
  rw [mem_grid_nbr] at hv hw h1 h2
  rcases hv with hv | hv | hv | hv <;> obtain ⟨e1, e2⟩ := hv <;> subst e1 <;> subst e2 <;>
    rcases hw with hw | hw | hw | hw <;> obtain ⟨e3, e4⟩ := hw <;> subst e3 <;> subst e4 <;> omega

theorem grid_ring_test : RingTest grid := by
  constructor
  · intro ⟨u1, u2⟩ ⟨v1, v2⟩ ⟨w1, w2⟩ ⟨p1, p2⟩ ⟨q1, q2⟩ hv hw hvw hp hq h1 h2 h3 h4
    simp only [ne_eq, Prod.mk.injEq] at hvw hp hq ⊢
    have e := grid_fourth_corner u1 u2 v1 v2 w1 w2 p1 p2 hv hw hvw hp h1 h2
    have f := grid_fourth_corner u1 u2 v1 v2 w1 w2 q1 q2 hv hw hvw hq h3 h4
    omega
  · intro ⟨u1, u2⟩ ⟨v1, v2⟩ hv
    rw [mem_grid_nbr] at hv
    refine ⟨(u1 + (v2 - u2), u2 + (v1 - u1)), (u1 - (v2 - u2), u2 - (v1 - u1)), ?_, ?_⟩
    · simp only [ne_eq, Prod.mk.injEq]
      omega
    · intro ⟨z1, z2⟩
      constructor
      · intro hz
        simp only [Prod.mk.injEq] at hz
        refine ⟨?_, ?_, (v1 + z1 - u1, v2 + z2 - u2), ?_, ?_, ?_⟩ <;>
          simp only [mem_grid_nbr, ne_eq, Prod.mk.injEq] <;> omega
      · rintro ⟨h1, h2, ⟨p1, p2⟩, h3, h4, h5⟩
        simp only [mem_grid_nbr, ne_eq, Prod.mk.injEq] at h1 h2 h3 h4 h5 ⊢
        rcases hv with hv | hv | hv | hv <;> rcases h1 with h1 | h1 | h1 | h1 <;>
          obtain ⟨e1, e2⟩ := hv <;> obtain ⟨e3, e4⟩ := h1 <;>
          subst e1 <;> subst e2 <;> subst e3 <;> subst e4 <;> omega

/-- On the grid the dots close to a cell are its eight surrounding cells. -/
theorem close_on_grid (u v : Int × Int) : u ∈ closeList grid v ↔ u ∈ moore v := by
  rw [mem_closeList]
  obtain ⟨a, b⟩ := u
  obtain ⟨c, d⟩ := v
  rw [mem_moore]
  constructor
  · rintro ⟨hne, h | h⟩
    · rw [mem_grid_nbr] at h
      omega
    · obtain ⟨⟨p1, p2⟩, _, hp1, hp2⟩ := exists_other_shared grid _ _ (a, b) h
      obtain ⟨⟨q1, q2⟩, hq, hq1, hq2⟩ := exists_other_shared grid _ _ (p1, p2) h
      simp only [mem_grid_nbr, ne_eq, Prod.mk.injEq] at hne hp1 hp2 hq hq1 hq2
      rcases hp1 with h1 | h1 | h1 | h1 <;> rcases hp2 with h2 | h2 | h2 | h2 <;>
        obtain ⟨e1, e2⟩ := h1 <;> obtain ⟨e3, e4⟩ := h2 <;> subst e1 <;> subst e2 <;>
        first
        | omega
        | (exfalso; rcases hq1 with h1 | h1 | h1 | h1 <;> omega)
  · intro h
    refine ⟨by simp only [ne_eq, Prod.mk.injEq]; omega, ?_⟩
    by_cases hl : a = c ∨ b = d
    · left
      rw [mem_grid_nbr]
      omega
    · right
      have hl' : a ≠ c ∧ b ≠ d := ⟨fun e => hl (Or.inl e), fun e => hl (Or.inr e)⟩
      refine two_le_shared grid (a, b) (c, d) (a, d) (c, b) ?_ ?_ ?_ ?_ ?_
      · simp only [ne_eq, Prod.mk.injEq]
        omega
      all_goals
        rw [mem_grid_nbr]
        omega

/-- On the grid the link rule is the rule with eight surrounding dots. -/
theorem link_rule_on_grid (F : Bool → Nat → Bool) :
    countingOver (closeList grid) F = countingOver moore F := by
  funext q v
  unfold countingOver
  have : (closeList grid v).Perm (moore v) :=
    (List.perm_ext_iff_of_nodup (closeList_nodup grid v) (moore_nodup v)).mpr
      (fun u => close_on_grid u v)
  rw [this.countP_eq]

end Emergence.DominoRuns
