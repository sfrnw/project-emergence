/-
Theorem 20 (Exact Proposal Symmetry Invariants, Exact Connected-Component Partition Conservation,
and Necessity of L2 on K_{1, N-1} for Strictly Local Radius-<=3 Graph Dynamics).
Lean 4 kernel verification (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/strictly_local_topological_conservation_theorem.md
-/

namespace Emergence.StrictlyLocalConservation

/-- Simple undirected graph on vertex type V. -/
structure SGraph (V : Type) where
  adj : V → V → Prop
  symm : ∀ {x y}, adj x y → adj y x
  loopless : ∀ x, ¬ adj x x

/-- Unordered edge equality predicate {x, y} = {u, v}. -/
def sameEdge {V : Type} (x y u v : V) : Prop :=
  (x = u ∧ y = v) ∨ (x = v ∧ y = u)

theorem sameEdge_symm {V : Type} {x y u v : V} (h : sameEdge x y u v) : sameEdge y x u v := by
  rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
  · exact Or.inr ⟨h2, h1⟩
  · exact Or.inl ⟨h2, h1⟩

/-- Symmetric single-edge toggle G ⊕ {u, v} (pure Prop, requires no DecidableEq). -/
def toggle {V : Type} (G : SGraph V) (u v : V) (huv : u ≠ v) : SGraph V where
  adj x y := (sameEdge x y u v ∧ ¬ G.adj x y) ∨ (¬ sameEdge x y u v ∧ G.adj x y)
  symm := by
    intro x y h
    rcases h with ⟨hs, hna⟩ | ⟨hns, ha⟩
    · exact Or.inl ⟨sameEdge_symm hs, fun h' => hna (G.symm h')⟩
    · exact Or.inr ⟨fun h' => hns (sameEdge_symm h'), G.symm ha⟩
  loopless := by
    intro x h
    have hns : ¬ sameEdge x x u v := by
      intro hs
      rcases hs with ⟨h1, h2⟩ | ⟨h1, h2⟩
      · exact huv (h1.symm.trans h2)
      · exact huv (h2.symm.trans h1)
    rcases h with ⟨hs, _⟩ | ⟨_, ha⟩
    · exact hns hs
    · exact G.loopless x ha

/-- 2-edge switch replacing {a, c}, {b, d} with {a, d}, {b, c} on 4 pairwise distinct vertices. -/
def switch2 {V : Type} (G : SGraph V) (a b c d : V)
    (_hab : a ≠ b) (_hac : a ≠ c) (had : a ≠ d) (hbc : b ≠ c) (_hbd : b ≠ d) (_hcd : c ≠ d) : SGraph V where
  adj x y :=
    ¬ (sameEdge x y a c ∨ sameEdge x y b d) ∧
    (sameEdge x y a d ∨ sameEdge x y b c ∨ G.adj x y)
  symm := by
    intro x y ⟨hrem, hrest⟩
    refine ⟨?_, ?_⟩
    · intro h
      apply hrem
      rcases h with h1 | h2
      · exact Or.inl (sameEdge_symm h1)
      · exact Or.inr (sameEdge_symm h2)
    · rcases hrest with h1 | h2 | h3
      · exact Or.inl (sameEdge_symm h1)
      · exact Or.inr (Or.inl (sameEdge_symm h2))
      · exact Or.inr (Or.inr (G.symm h3))
  loopless := by
    intro x ⟨_, hrest⟩
    rcases hrest with h1 | h2 | h3
    · rcases h1 with ⟨e1, e2⟩ | ⟨e1, e2⟩
      · exact had (e1.symm.trans e2)
      · exact had (e2.symm.trans e1)
    · rcases h2 with ⟨e1, e2⟩ | ⟨e1, e2⟩
      · exact hbc (e1.symm.trans e2)
      · exact hbc (e2.symm.trans e1)
    · exact G.loopless x h3

/-- Graph reachability (reflexive-transitive closure of adjacency). -/
inductive Reachable {V : Type} (G : SGraph V) : V → V → Prop
  | refl (x : V) : Reachable G x x
  | step {x y z : V} : G.adj x y → Reachable G y z → Reachable G x z

theorem Reachable.single {V : Type} {G : SGraph V} {x y : V} (h : G.adj x y) :
    Reachable G x y :=
  Reachable.step h (Reachable.refl y)

theorem Reachable.trans {V : Type} {G : SGraph V} {x y z : V}
    (h1 : Reachable G x y) (h2 : Reachable G y z) : Reachable G x z := by
  induction h1 with
  | refl => exact h2
  | step hadj _ ih => exact Reachable.step hadj (ih h2)

theorem Reachable.symm {V : Type} {G : SGraph V} {x y : V} (h : Reachable G x y) :
    Reachable G y x := by
  induction h with
  | refl => exact Reachable.refl _
  | step hadj _ ih => exact ih.trans (Reachable.single (G.symm hadj))

/-- Helper: toggling {u, v} leaves every edge not equal to {u, v} unchanged. -/
theorem toggle_adj_of_ne {V : Type} (G : SGraph V) (u v : V) (huv : u ≠ v)
    {x y : V} (h : ¬ sameEdge x y u v) :
    (toggle G u v huv).adj x y ↔ G.adj x y := by
  constructor
  · intro ha
    rcases ha with ⟨hs, _⟩ | ⟨_, ha'⟩
    · exact False.elim (h hs)
    · exact ha'
  · intro ha
    exact Or.inr ⟨h, ha⟩

/-- Theorem 20 Part 1 (L2 Neighborhood Invariance):
    For any vertex z ∉ {u, v}, its entire neighborhood (hence degree d_z and common-neighbor
    witness membership z ∈ N(u) ∩ N(v)) is strictly identical in G and G ⊕ {u, v}. -/
theorem l2_center_neighborhood_invariant {V : Type} (G : SGraph V) (u v z : V) (huv : u ≠ v)
    (hzu : z ≠ u) (hzv : z ≠ v) :
    ∀ w, (toggle G u v huv).adj z w ↔ G.adj z w := by
  intro w
  apply toggle_adj_of_ne
  intro hs
  rcases hs with ⟨h1, _⟩ | ⟨h1, _⟩
  · exact hzu h1
  · exact hzv h1

/-- Helper lemma: if u and v are reachable from each other in both G and G ⊕ {u, v},
    then G and G ⊕ {u, v} have IDENTICAL reachability between every pair of vertices! -/
private theorem toggle_preserves_reachable_of_witness {V : Type} (G : SGraph V) (u v : V) (huv : u ≠ v)
    (huv_G : Reachable G u v) (huv_G' : Reachable (toggle G u v huv) u v) :
    ∀ x y, Reachable (toggle G u v huv) x y ↔ Reachable G x y := by
  intro x y
  constructor
  · intro h
    induction h with
    | refl => exact Reachable.refl _
    | @step a b _ hadj _ ih =>
      rcases hadj with ⟨hs, _⟩ | ⟨_, haG⟩
      · rcases hs with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · exact huv_G.trans ih
        · exact huv_G.symm.trans ih
      · exact Reachable.step haG ih
  · intro h
    induction h with
    | refl => exact Reachable.refl _
    | @step a b _ hadj _ ih =>
      by_cases hs : sameEdge a b u v
      · rcases hs with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · exact huv_G'.trans ih
        · exact huv_G'.symm.trans ih
      · exact Reachable.step ((toggle_adj_of_ne G u v huv hs).mpr hadj) ih

/-- Theorem 20 Part 2 (L2 Connected-Component Partition Conservation):
    Toggling {u, v} with a shared neighbor z (u - z - v) strictly preserves graph reachability
    between EVERY pair of vertices (x, y). Zero bridges can break; zero components can merge! -/
theorem l2_preserves_reachable {V : Type} (G : SGraph V) (u v z : V) (huv : u ≠ v)
    (hzu : G.adj z u) (hzv : G.adj z v) :
    ∀ x y, Reachable (toggle G u v huv) x y ↔ Reachable G x y := by
  have hne_zu : z ≠ u := fun h => G.loopless u (h ▸ hzu)
  have hne_zv : z ≠ v := fun h => G.loopless v (h ▸ hzv)
  have hzu' : (toggle G u v huv).adj z u :=
    (l2_center_neighborhood_invariant G u v z huv hne_zu hne_zv u).mpr hzu
  have hzv' : (toggle G u v huv).adj z v :=
    (l2_center_neighborhood_invariant G u v z huv hne_zu hne_zv v).mpr hzv
  exact toggle_preserves_reachable_of_witness G u v huv
    ((Reachable.single (G.symm hzu)).trans (Reachable.single hzv))
    ((Reachable.single ((toggle G u v huv).symm hzu')).trans (Reachable.single hzv'))

/-- Theorem 20 Part 2 (L3 Connected-Component Partition Conservation):
    Toggling {u, v} along a 3-path u - z1 - z2 - v (z1, z2 ∉ {u, v}) strictly preserves
    reachability between EVERY pair of vertices (x, y). -/
theorem l3_preserves_reachable {V : Type} (G : SGraph V) (u v z1 z2 : V)
    (huv : u ≠ v) (hz1u : z1 ≠ u) (hz1v : z1 ≠ v) (hz2u : z2 ≠ u) (hz2v : z2 ≠ v)
    (he1 : G.adj u z1) (he2 : G.adj z1 z2) (he3 : G.adj z2 v) :
    ∀ x y, Reachable (toggle G u v huv) x y ↔ Reachable G x y := by
  have he1' : (toggle G u v huv).adj u z1 :=
    (toggle G u v huv).symm ((l2_center_neighborhood_invariant G u v z1 huv hz1u hz1v u).mpr (G.symm he1))
  have he2' : (toggle G u v huv).adj z1 z2 :=
    (l2_center_neighborhood_invariant G u v z1 huv hz1u hz1v z2).mpr he2
  have he3' : (toggle G u v huv).adj z2 v :=
    (l2_center_neighborhood_invariant G u v z2 huv hz2u hz2v v).mpr he3
  exact toggle_preserves_reachable_of_witness G u v huv
    ((Reachable.single he1).trans ((Reachable.single he2).trans (Reachable.single he3)))
    ((Reachable.single he1').trans ((Reachable.single he2').trans (Reachable.single he3')))

/-- Theorem 20 Part 2 (LS z-Bridged 2-Switch Connected-Component Partition Conservation):
    Replacing {a, c}, {b, d} with {a, d}, {b, c} when z ∉ {a, b, c, d} bridges {a, b}
    strictly preserves reachability between EVERY pair of vertices (x, y). -/
theorem ls_preserves_reachable {V : Type} (G : SGraph V) (z a b c d : V)
    (hab : a ≠ b) (hac : a ≠ c) (had : a ≠ d) (hbc : b ≠ c) (hbd : b ≠ d) (hcd : c ≠ d)
    (hza : z ≠ a) (hzb : z ≠ b) (hzc : z ≠ c) (hzd : z ≠ d)
    (he_za : G.adj z a) (he_zb : G.adj z b) (he_ac : G.adj a c) (he_bd : G.adj b d) :
    ∀ x y, Reachable (switch2 G a b c d hab hac had hbc hbd hcd) x y ↔ Reachable G x y := by
  let G' := switch2 G a b c d hab hac had hbc hbd hcd
  have hza' : G'.adj z a := by
    refine ⟨?_, Or.inr (Or.inr he_za)⟩
    intro h
    rcases h with (⟨h1, _⟩ | ⟨h1, _⟩) | (⟨h1, _⟩ | ⟨h1, _⟩)
    · exact hza h1
    · exact hzc h1
    · exact hzb h1
    · exact hzd h1
  have hzb' : G'.adj z b := by
    refine ⟨?_, Or.inr (Or.inr he_zb)⟩
    intro h
    rcases h with (⟨h1, _⟩ | ⟨h1, _⟩) | (⟨h1, _⟩ | ⟨h1, _⟩)
    · exact hza h1
    · exact hzc h1
    · exact hzb h1
    · exact hzd h1
  have had' : G'.adj a d := by
    refine ⟨?_, Or.inl (Or.inl ⟨rfl, rfl⟩)⟩
    intro h
    rcases h with (⟨_, h2⟩ | ⟨h1, _⟩) | (⟨h1, _⟩ | ⟨h1, _⟩)
    · exact hcd h2.symm
    · exact hac h1
    · exact hab h1
    · exact had h1
  have hbc' : G'.adj b c := by
    refine ⟨?_, Or.inr (Or.inl (Or.inl ⟨rfl, rfl⟩))⟩
    intro h
    rcases h with (⟨h1, _⟩ | ⟨h1, _⟩) | (⟨_, h2⟩ | ⟨h1, _⟩)
    · exact hab h1.symm
    · exact hbc h1
    · exact hcd h2
    · exact hbd h1
  have had_G : Reachable G a d :=
    (Reachable.single (G.symm he_za)).trans ((Reachable.single he_zb).trans (Reachable.single he_bd))
  have hbc_G : Reachable G b c :=
    (Reachable.single (G.symm he_zb)).trans ((Reachable.single he_za).trans (Reachable.single he_ac))
  have hac_G' : Reachable G' a c :=
    (Reachable.single (G'.symm hza')).trans ((Reachable.single hzb').trans (Reachable.single hbc'))
  have hbd_G' : Reachable G' b d :=
    (Reachable.single (G'.symm hzb')).trans ((Reachable.single hza').trans (Reachable.single had'))
  intro x y
  constructor
  · intro h
    induction h with
    | refl => exact Reachable.refl _
    | @step p q _ hadj _ ih =>
      rcases hadj with ⟨_, hrest⟩
      rcases hrest with h1 | h2 | h3
      · rcases h1 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · exact had_G.trans ih
        · exact had_G.symm.trans ih
      · rcases h2 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · exact hbc_G.trans ih
        · exact hbc_G.symm.trans ih
      · exact Reachable.step h3 ih
  · intro h
    induction h with
    | refl => exact Reachable.refl _
    | @step p q _ hadj _ ih =>
      by_cases hrem : sameEdge p q a c ∨ sameEdge p q b d
      · rcases hrem with (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) | (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩)
        · exact hac_G'.trans ih
        · exact hac_G'.symm.trans ih
        · exact hbd_G'.trans ih
        · exact hbd_G'.symm.trans ih
      · exact Reachable.step ⟨hrem, Or.inr (Or.inr hadj)⟩ ih

/-- Star graph K_{1, n-1} on Fin n (vertex 0 is center, all i ≠ 0 are leaves). -/
def starGraph (n : Nat) : SGraph (Fin n) where
  adj x y := (x.val = 0 ∧ y.val ≠ 0) ∨ (y.val = 0 ∧ x.val ≠ 0)
  symm := by
    intro x y h
    rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact Or.inr ⟨h1, h2⟩
    · exact Or.inl ⟨h1, h2⟩
  loopless := by
    intro x h
    rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩ <;> exact h2 h1

/-- Theorem 20 Part 4 (Necessity of L2):
    On the star graph K_{1, n-1}, NO valid L3 4-tuple (pairwise distinct u, z1, z2, v forming a 3-path)
    exists for ANY n! Every leaf has degree 1, so no path of length 3 exists in K_{1, n-1}. -/
theorem star_has_no_l3_move (n : Nat) (u z1 z2 v : Fin n)
    (huz2 : u ≠ z2) (hz1v : z1 ≠ v)
    (he1 : (starGraph n).adj u z1) (he2 : (starGraph n).adj z1 z2) (he3 : (starGraph n).adj z2 v) :
    False := by
  simp only [starGraph] at he1 he2 he3
  rcases he1 with ⟨hu0, hz1⟩ | ⟨hz10, _⟩
  · rcases he2 with ⟨hz10, _⟩ | ⟨hz20, _⟩
    · exact hz1 hz10
    · exact huz2 (Fin.ext (hu0.trans hz20.symm))
  · rcases he2 with ⟨_, hz2⟩ | ⟨_, hz1ne⟩
    · rcases he3 with ⟨hz20, _⟩ | ⟨hv0, _⟩
      · exact hz2 hz20
      · exact hz1v (Fin.ext (hz10.trans hv0.symm))
    · exact hz1ne hz10

/-- Theorem 20 Part 4 (Necessity of L2):
    On the star graph K_{1, n-1}, NO valid LS 5-tuple (z-a, z-b, a-c with a ≠ b, z ≠ c)
    exists for ANY n! -/
theorem star_has_no_ls_move (n : Nat) (z a b c : Fin n)
    (hab : a ≠ b) (hzc : z ≠ c)
    (hza : (starGraph n).adj z a) (hzb : (starGraph n).adj z b) (hac : (starGraph n).adj a c) :
    False := by
  simp only [starGraph] at hza hzb hac
  rcases hza with ⟨hz0, ha⟩ | ⟨ha0, hz⟩
  · rcases hac with ⟨ha0', _⟩ | ⟨hc0, _⟩
    · exact ha ha0'
    · exact hzc (Fin.ext (hz0.trans hc0.symm))
  · rcases hzb with ⟨hz0, _⟩ | ⟨hb0, _⟩
    · exact hz hz0
    · exact hab (Fin.ext (ha0.trans hb0.symm))

end Emergence.StrictlyLocalConservation
