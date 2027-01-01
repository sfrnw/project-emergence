/-
Second-order counting rules with linked neighbors: no finite pattern travels.
Lean 4 kernel verification (core library only).
Companion prose proof: mathematics/proofs/no_travelers_under_neighbor_counts.md

A rule of second order computes  next(v) = R(now)(v) XOR previous(v).
The main statements concern R(now)(v) = F(now v, n v), where n v counts the live linked
neighbors of v on the infinite square grid. They hold for every F with F(0,0) = 0.
-/

namespace Emergence.SecondOrderTravelers

/-! ## States and the second-order step -/

/-- The two latest configurations. A configuration marks the live cells. -/
structure State (V : Type) where
  prev : V → Bool
  now : V → Bool

/-- One tick: the reaction `R now`, combined with the previous configuration by XOR. -/
def step {V : Type} (R : (V → Bool) → V → Bool) (s : State V) : State V :=
  ⟨s.now, fun v => xor (R s.now v) (s.prev v)⟩

def run {V : Type} (R : (V → Bool) → V → Bool) (s : State V) : Nat → State V
  | 0 => s
  | t + 1 => step R (run R s t)

/-- Only finitely many cells are live. -/
def FiniteSupport {V : Type} (q : V → Bool) : Prop :=
  ∃ L : List V, ∀ v, q v = true → v ∈ L

def FinitePattern {V : Type} (s : State V) : Prop :=
  FiniteSupport s.prev ∧ FiniteSupport s.now

/-- Some cell is live in at least one of the two configurations. -/
def Nonempty {V : Type} (s : State V) : Prop :=
  ∃ v, s.prev v = true ∨ s.now v = true

/-! ## Graphs given by neighbor lists -/

/-- A simple graph in which every vertex has a finite list of neighbors. -/
structure Graph (V : Type) where
  nbr : V → List V
  nodup : ∀ v, (nbr v).Nodup
  symm : ∀ u v, u ∈ nbr v → v ∈ nbr u
  loopless : ∀ v, v ∉ nbr v

/-- Number of live linked neighbors. -/
def liveCount {V : Type} (G : Graph V) (q : V → Bool) (v : V) : Nat :=
  (G.nbr v).countP q

/-- The reaction of a counting rule. -/
def counting {V : Type} (G : Graph V) (F : Bool → Nat → Bool) (q : V → Bool) (v : V) : Bool :=
  F (q v) (liveCount G q v)

/-! ## The only two facts about the reaction that the argument uses -/

/-- A dead cell without live neighbors does not react. -/
def Quiet {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) : Prop :=
  ∀ q v, q v = false → (∀ u, u ∈ G.nbr v → q u = false) → R q v = false

/-- A dead cell with exactly one live neighbor reacts with the constant `c`. -/
def SingleResponse {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (c : Bool) : Prop :=
  ∀ q v u, q v = false → u ∈ G.nbr v → q u = true →
    (∀ w, w ∈ G.nbr v → q w = true → w = u) → R q v = c

theorem countP_eq_one_of_unique {V : Type} (q : V → Bool) (u : V) :
    ∀ L : List V, L.Nodup → u ∈ L → q u = true → (∀ w, w ∈ L → q w = true → w = u) →
      L.countP q = 1
  | [], _, h, _, _ => by cases h
  | a :: L, hn, hu, hq, hw => by
    rw [List.nodup_cons] at hn
    by_cases hau : a = u
    · subst hau
      have h0 : L.countP q = 0 := by
        rw [List.countP_eq_zero]
        intro w hwL hqw
        exact hn.1 (hw w (List.mem_cons_of_mem _ hwL) hqw ▸ hwL)
      rw [List.countP_cons_of_pos hq, h0]
    · have hqa : ¬ q a = true := fun h => hau (hw a List.mem_cons_self h)
      rw [List.countP_cons_of_neg hqa]
      refine countP_eq_one_of_unique q u L hn.2 ?_ hq
        (fun w h => hw w (List.mem_cons_of_mem _ h))
      cases hu with
      | head => exact absurd rfl hau
      | tail _ h => exact h

theorem counting_quiet {V : Type} (G : Graph V) (F : Bool → Nat → Bool)
    (h0 : F false 0 = false) : Quiet G (counting G F) := by
  intro q v hv hn
  have : liveCount G q v = 0 := by
    unfold liveCount
    rw [List.countP_eq_zero]
    intro u hu hq
    rw [hn u hu] at hq
    cases hq
  simp only [counting, hv, this, h0]

theorem counting_single {V : Type} (G : Graph V) (F : Bool → Nat → Bool) :
    SingleResponse G (counting G F) (F false 1) := by
  intro q v u hv hu hq hw
  have : liveCount G q v = 1 := countP_eq_one_of_unique q u _ (G.nodup v) hu hq hw
  simp only [counting, hv, this]

/-! ## Sides of a pattern -/

/-- Every live cell has height at most `a`. -/
def Below {V : Type} (h : V → Int) (q : V → Bool) (a : Int) : Prop :=
  ∀ v, q v = true → h v ≤ a

/-- The largest height of a live cell is `a`. -/
def Top {V : Type} (h : V → Int) (q : V → Bool) (a : Int) : Prop :=
  Below h q a ∧ ∃ v, q v = true ∧ h v = a

/-- A height that changes by at most one along a link. -/
def Lipschitz {V : Type} (G : Graph V) (h : V → Int) : Prop :=
  ∀ u v, u ∈ G.nbr v → h u ≤ h v + 1

/-- A height with an upward link everywhere and at most one downward link everywhere. -/
structure Side {V : Type} (G : Graph V) (h : V → Int) : Prop where
  lip : Lipschitz G h
  up : ∀ v, ∃ w, w ∈ G.nbr v ∧ h w = h v + 1
  down : ∀ w u v, u ∈ G.nbr w → v ∈ G.nbr w → h u < h w → h v < h w → u = v

/-- Two independent axes. All four directions are sides and a link moves along one axis only. -/
structure Axes {V : Type} (G : Graph V) (x y : V → Int) : Prop where
  east : Side G x
  west : Side G (fun v => -x v)
  north : Side G y
  south : Side G (fun v => -y v)
  taxi : ∀ u v, u ∈ G.nbr v → (x u - x v).natAbs + (y u - y v).natAbs ≤ 1

theorem exists_max_on_list {V : Type} (h : V → Int) (q : V → Bool) :
    ∀ L : List V, (∃ v, v ∈ L ∧ q v = true) →
      ∃ v, v ∈ L ∧ q v = true ∧ ∀ w, w ∈ L → q w = true → h w ≤ h v
  | [], hex => by obtain ⟨v, hv, _⟩ := hex; cases hv
  | a :: L, hex => by
    by_cases hL : ∃ v, v ∈ L ∧ q v = true
    · obtain ⟨m, hm, hqm, hmax⟩ := exists_max_on_list h q L hL
      by_cases ha : q a = true ∧ h m < h a
      · refine ⟨a, List.mem_cons_self, ha.1, ?_⟩
        intro w hw hqw
        cases hw with
        | head => exact Int.le_refl _
        | tail _ hw => have := hmax w hw hqw; omega
      · refine ⟨m, List.mem_cons_of_mem _ hm, hqm, ?_⟩
        intro w hw hqw
        cases hw with
        | head =>
          by_cases hlt : h m < h a
          · exact absurd ⟨hqw, hlt⟩ ha
          · omega
        | tail _ hw => exact hmax w hw hqw
    · obtain ⟨v, hv, hqv⟩ := hex
      cases hv with
      | head =>
        refine ⟨a, List.mem_cons_self, hqv, ?_⟩
        intro w hw hqw
        cases hw with
        | head => exact Int.le_refl _
        | tail _ hw => exact absurd ⟨w, hw, hqw⟩ hL
      | tail _ hv => exact absurd ⟨v, hv, hqv⟩ hL

theorem exists_top {V : Type} (h : V → Int) (q : V → Bool) (hf : FiniteSupport q)
    (hne : ∃ v, q v = true) : ∃ a, Top h q a := by
  obtain ⟨L, hL⟩ := hf
  obtain ⟨v, hv⟩ := hne
  obtain ⟨m, _, hqm, hmax⟩ := exists_max_on_list h q L ⟨v, hL v hv, hv⟩
  exact ⟨h m, fun w hw => hmax w (hL w hw) hw, m, hqm, rfl⟩

/-! ## One step near a side -/

/-- Influence crosses one link per tick. -/
theorem step_below_succ {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (h : V → Int) (hl : Lipschitz G h) (s : State V) (a : Int)
    (hp : Below h s.prev (a + 1)) (hn : Below h s.now a) : Below h (step R s).now (a + 1) := by
  intro w hw
  by_cases hgt : h w ≤ a + 1
  · exact hgt
  · exfalso
    have hnw : s.now w = false := by
      cases hq : s.now w with
      | false => rfl
      | true => have := hn w hq; omega
    have hpw : s.prev w = false := by
      cases hq : s.prev w with
      | false => rfl
      | true => have := hp w hq; omega
    have hr : R s.now w = false := by
      apply hR _ _ hnw
      intro u hu
      cases hq : s.now u with
      | false => rfl
      | true =>
        have h1 := hn u hq
        have h2 := hl w u (G.symm u w hu)
        omega
    simp [step, hr, hpw] at hw

/-- If a single live neighbor has no effect, a side never moves outward. -/
theorem step_below_of_single_false {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool)
    (hR : Quiet G R) (h1 : SingleResponse G R false) (h : V → Int) (hs : Side G h)
    (s : State V) (a : Int) (hp : Below h s.prev a) (hn : Below h s.now a) :
    Below h (step R s).now a := by
  intro w hw
  by_cases hgt : h w ≤ a
  · exact hgt
  · exfalso
    have hnw : s.now w = false := by
      cases hq : s.now w with
      | false => rfl
      | true => have := hn w hq; omega
    have hpw : s.prev w = false := by
      cases hq : s.prev w with
      | false => rfl
      | true => have := hp w hq; omega
    have hr : R s.now w = false := by
      by_cases hex : ∃ u, u ∈ G.nbr w ∧ s.now u = true
      · obtain ⟨u, hu, hqu⟩ := hex
        apply h1 _ _ u hnw hu hqu
        intro u' hu' hqu'
        have e1 := hn u hqu
        have e2 := hn u' hqu'
        exact hs.down w u' u hu' hu (by omega) (by omega)
      · apply hR _ _ hnw
        intro u hu
        cases hq : s.now u with
        | false => rfl
        | true => exact absurd ⟨u, hu, hq⟩ hex
    simp [step, hr, hpw] at hw

/-- The present configuration reaches height `a` and the previous one does not reach beyond. -/
def Rising {V : Type} (h : V → Int) (s : State V) (a : Int) : Prop :=
  Top h s.now a ∧ Below h s.prev a

/-- If a single live neighbor gives birth, a rising side moves outward by one. -/
theorem step_rising {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool)
    (hR : Quiet G R) (h1 : SingleResponse G R true) (h : V → Int) (hs : Side G h)
    (s : State V) (a : Int) (hr : Rising h s a) : Rising h (step R s) (a + 1) := by
  obtain ⟨⟨hn, v, hv, hva⟩, hp⟩ := hr
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · exact step_below_succ G R hR h hs.lip s a (fun w hw => by have := hp w hw; omega) hn
  · obtain ⟨w, hw, hwh⟩ := hs.up v
    refine ⟨w, ?_, by omega⟩
    have hnw : s.now w = false := by
      cases hq : s.now w with
      | false => rfl
      | true => have := hn w hq; omega
    have hpw : s.prev w = false := by
      cases hq : s.prev w with
      | false => rfl
      | true => have := hp w hq; omega
    have hvw : v ∈ G.nbr w := G.symm w v hw
    have hbirth : R s.now w = true := by
      apply h1 _ _ v hnw hvw hv
      intro u hu hqu
      have := hn u hqu
      exact hs.down w u v hu hvw (by omega) (by omega)
    simp [step, hbirth, hpw]
  · intro w hw
    have := hn w hw
    omega

theorem run_rising {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool)
    (hR : Quiet G R) (h1 : SingleResponse G R true) (h : V → Int) (hs : Side G h)
    (s : State V) (t : Nat) (a : Int) (hr : Rising h (run R s t) a) :
    ∀ k : Nat, Rising h (run R s (t + k)) (a + k)
  | 0 => by simpa using hr
  | k + 1 => by
    have := step_rising G R hR h1 h hs _ _ (run_rising G R hR h1 h hs s t a hr k)
    have e : a + ((k + 1 : Nat) : Int) = a + (k : Int) + 1 := by omega
    rw [e]
    exact this

/-! ## Finite nonempty patterns stay finite and nonempty -/

theorem step_finite {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (s : State V) (hf : FinitePattern s) : FinitePattern (step R s) := by
  obtain ⟨⟨P, hP⟩, N, hN⟩ := hf
  refine ⟨⟨N, hN⟩, P ++ (N ++ N.flatMap G.nbr), ?_⟩
  intro v hv
  by_cases hp : s.prev v = true
  · exact List.mem_append_left _ (hP v hp)
  · apply List.mem_append_right
    by_cases hn : s.now v = true
    · exact List.mem_append_left _ (hN v hn)
    · apply List.mem_append_right
      have hp' : s.prev v = false := by simpa using hp
      have hn' : s.now v = false := by simpa using hn
      by_cases hex : ∃ u, u ∈ G.nbr v ∧ s.now u = true
      · obtain ⟨u, hu, hq⟩ := hex
        exact List.mem_flatMap.mpr ⟨u, hN u hq, G.symm u v hu⟩
      · have : R s.now v = false := by
          apply hR _ _ hn'
          intro u hu
          cases hq : s.now u with
          | false => rfl
          | true => exact absurd ⟨u, hu, hq⟩ hex
        simp [step, this, hp'] at hv

theorem step_nonempty {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (s : State V) (hne : Nonempty s) : Nonempty (step R s) := by
  by_cases hn : ∃ v, s.now v = true
  · obtain ⟨v, hv⟩ := hn
    exact ⟨v, Or.inl hv⟩
  · have hdead : ∀ v, s.now v = false := by
      intro v
      cases hq : s.now v with
      | false => rfl
      | true => exact absurd ⟨v, hq⟩ hn
    obtain ⟨v, hv | hv⟩ := hne
    · refine ⟨v, Or.inr ?_⟩
      have : R s.now v = false := hR _ _ (hdead v) (fun u _ => hdead u)
      simp [step, this, hv]
    · exact absurd ⟨v, hv⟩ hn

theorem run_finite {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (s : State V) (hf : FinitePattern s) : ∀ t, FinitePattern (run R s t)
  | 0 => hf
  | t + 1 => step_finite G R hR _ (run_finite G R hR s hf t)

theorem run_nonempty {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (s : State V) (hne : Nonempty s) : ∀ t, Nonempty (run R s t)
  | 0 => hne
  | t + 1 => step_nonempty G R hR _ (run_nonempty G R hR s hne t)

/-! ## A side either rises for good or falls in every tick -/

/-- The previous configuration reaches height `b` and the present one stays strictly below. -/
def Falling {V : Type} (h : V → Int) (s : State V) (b : Int) : Prop :=
  Top h s.prev b ∧ Below h s.now (b - 1)

theorem rising_or_falling {V : Type} (h : V → Int) (s : State V) (hf : FinitePattern s)
    (hne : Nonempty s) : (∃ a, Rising h s a) ∨ (∃ b, Falling h s b) := by
  by_cases hn : ∃ v, s.now v = true
  · obtain ⟨a, ha⟩ := exists_top h s.now hf.2 hn
    by_cases hp : Below h s.prev a
    · exact Or.inl ⟨a, ha, hp⟩
    · have hex : ∃ v, s.prev v = true := by
        apply Classical.byContradiction
        intro hno
        exact hp (fun v hv => absurd ⟨v, hv⟩ hno)
      obtain ⟨b, hb⟩ := exists_top h s.prev hf.1 hex
      have hab : a < b := by
        apply Classical.byContradiction
        intro hge
        exact hp (fun v hv => by have := hb.1 v hv; omega)
      exact Or.inr ⟨b, hb, fun v hv => by have := ha.1 v hv; omega⟩
  · obtain ⟨v, hv | hv⟩ := hne
    · obtain ⟨b, hb⟩ := exists_top h s.prev hf.1 ⟨v, hv⟩
      exact Or.inr ⟨b, hb, fun w hw => absurd ⟨w, hw⟩ hn⟩
    · exact absurd ⟨v, hv⟩ hn

/-- As long as a side has not started to rise, it has lost at least one row per tick. -/
theorem falling_since_start {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool)
    (hR : Quiet G R) (h1 : SingleResponse G R true) (h : V → Int) (hs : Side G h)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s) (b₀ : Int) (hb₀ : Top h s.prev b₀) :
    ∀ t : Nat, (¬ ∃ a, Rising h (run R s t) a) →
      ∃ b, Falling h (run R s t) b ∧ b ≤ b₀ - t
  | 0, hno => by
    obtain ⟨b, hb⟩ := (rising_or_falling h _ hf hne).resolve_left hno
    refine ⟨b, hb, ?_⟩
    obtain ⟨v, hv, hvb⟩ := hb.1.2
    have := hb₀.1 v hv
    omega
  | t + 1, hno => by
    have hno' : ¬ ∃ a, Rising h (run R s t) a := by
      intro ⟨a, ha⟩
      exact hno ⟨a + 1, step_rising G R hR h1 h hs _ a ha⟩
    obtain ⟨b, hb, hbt⟩ := falling_since_start G R hR h1 h hs s hf hne b₀ hb₀ t hno'
    obtain ⟨b', hb'⟩ := (rising_or_falling h _ (run_finite G R hR s hf (t + 1))
      (run_nonempty G R hR s hne (t + 1))).resolve_left hno
    refine ⟨b', hb', ?_⟩
    obtain ⟨v, hv, hvb⟩ := hb'.1.2
    have := hb.2 v hv
    omega

/-! ## Patterns that return after a shift -/

/-- After the shift `σ` the state `s'` looks like the state `s`. -/
def Shifted {V : Type} (σ : V → V) (s s' : State V) : Prop :=
  ∀ v, s'.prev (σ v) = s.prev v ∧ s'.now (σ v) = s.now v

/-- `σ` is onto and raises the height of every cell by `d`. -/
def Raises {V : Type} (σ : V → V) (h : V → Int) (d : Int) : Prop :=
  (∀ w, ∃ v, σ v = w) ∧ ∀ v, h (σ v) = h v + d

theorem side_speed_of_return {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool)
    (hR : Quiet G R) (h1 : SingleResponse G R true) (h : V → Int) (hs : Side G h)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s) (T : Nat) (σ : V → V) (d : Int)
    (hσ : Raises σ h d) (hret : Shifted σ s (run R s T)) : d = T ∨ d ≤ -(T : Int) := by
  by_cases hrise : ∃ a, Rising h s a
  · left
    obtain ⟨a, ha⟩ := hrise
    have hT := run_rising G R hR h1 h hs s 0 a ha T
    rw [Nat.zero_add] at hT
    obtain ⟨⟨hb, w, hw, hwa⟩, _⟩ := hT
    obtain ⟨⟨hb', v, hv, hva⟩, _⟩ := ha
    have e1 := hb (σ v) (by rw [(hret v).2]; exact hv)
    obtain ⟨u, hu⟩ := hσ.1 w
    have e2 := hb' u (by rw [← (hret u).2, hu]; exact hw)
    have e3 := hσ.2 u
    have e4 := hσ.2 v
    rw [hu] at e3
    omega
  · right
    obtain ⟨b₀, hb₀⟩ := (rising_or_falling h s hf hne).resolve_left hrise
    have hno : ¬ ∃ a, Rising h (run R s T) a := by
      intro ⟨a, ⟨hb, w, hw, hwa⟩, hp⟩
      apply hrise
      refine ⟨a - d, ⟨?_, ?_⟩, ?_⟩
      · intro v hv
        have := hb (σ v) (by rw [(hret v).2]; exact hv)
        have := hσ.2 v
        omega
      · obtain ⟨u, hu⟩ := hσ.1 w
        refine ⟨u, by rw [← (hret u).2, hu]; exact hw, ?_⟩
        have := hσ.2 u
        rw [hu] at this
        omega
      · intro v hv
        have := hp (σ v) (by rw [(hret v).1]; exact hv)
        have := hσ.2 v
        omega
    obtain ⟨b, hb, hbT⟩ := falling_since_start G R hR h1 h hs s hf hne b₀ hb₀.1 T hno
    obtain ⟨v, hv, hvb⟩ := hb₀.1.2
    have := hb.1.1 (σ v) (by rw [(hret v).1]; exact hv)
    have := hσ.2 v
    omega

/-- Every height that changes by at most one along a link grows by at most one per tick. -/
theorem run_below_add {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (h : V → Int) (hl : Lipschitz G h) (s : State V) (m : Int)
    (hp : Below h s.prev m) (hn : Below h s.now m) :
    ∀ t : Nat, Below h (run R s t).prev (m + t) ∧ Below h (run R s t).now (m + t)
  | 0 => by simpa using ⟨hp, hn⟩
  | t + 1 => by
    obtain ⟨ip, iq⟩ := run_below_add G R hR h hl s m hp hn t
    have e : m + ((t + 1 : Nat) : Int) = m + (t : Int) + 1 := by omega
    rw [e]
    refine ⟨fun v hv => ?_, ?_⟩
    · have := iq v hv
      omega
    · exact step_below_succ G R hR h hl _ _ (fun v hv => by have := ip v hv; omega) iq

theorem run_below_const {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (h1 : SingleResponse G R false) (h : V → Int) (hs : Side G h) (s : State V) (m : Int)
    (hp : Below h s.prev m) (hn : Below h s.now m) :
    ∀ t : Nat, Below h (run R s t).prev m ∧ Below h (run R s t).now m
  | 0 => ⟨hp, hn⟩
  | t + 1 => by
    obtain ⟨ip, iq⟩ := run_below_const G R hR h1 h hs s m hp hn t
    exact ⟨iq, step_below_of_single_false G R hR h1 h hs _ _ ip iq⟩

/-- A nonempty finite pattern has a highest cell over both configurations. -/
theorem exists_joint_top {V : Type} (h : V → Int) (s : State V) (hf : FinitePattern s)
    (hne : Nonempty s) :
    ∃ m, Below h s.prev m ∧ Below h s.now m ∧ ∃ v, (s.prev v = true ∨ s.now v = true) ∧ h v = m := by
  obtain ⟨⟨P, hP⟩, N, hN⟩ := hf
  have hfin : FiniteSupport (fun v => s.prev v || s.now v) := by
    refine ⟨P ++ N, fun v hv => ?_⟩
    simp only [Bool.or_eq_true] at hv
    cases hv with
    | inl hv => exact List.mem_append_left _ (hP v hv)
    | inr hv => exact List.mem_append_right _ (hN v hv)
  obtain ⟨v, hv⟩ := hne
  obtain ⟨m, hm, w, hw, hwm⟩ := exists_top h _ hfin ⟨v, by simpa using hv⟩
  refine ⟨m, fun u hu => hm u (by simp [hu]), fun u hu => hm u (by simp [hu]), w, ?_, hwm⟩
  simpa using hw

/-- A return cannot outrun the light cone. -/
theorem shift_le_of_return {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool) (hR : Quiet G R)
    (h : V → Int) (hl : Lipschitz G h) (s : State V) (hf : FinitePattern s) (hne : Nonempty s)
    (T : Nat) (σ : V → V) (d : Int) (hd : ∀ v, h (σ v) = h v + d)
    (hret : Shifted σ s (run R s T)) : d ≤ T := by
  obtain ⟨m, hp, hn, v, hv, hvm⟩ := exists_joint_top h s hf hne
  obtain ⟨ep, en⟩ := run_below_add G R hR h hl s m hp hn T
  have hdv := hd v
  cases hv with
  | inl hv => have := ep (σ v) (by rw [(hret v).1]; exact hv); omega
  | inr hv => have := en (σ v) (by rw [(hret v).2]; exact hv); omega

theorem shift_nonpos_of_return {V : Type} (G : Graph V) (R : (V → Bool) → V → Bool)
    (hR : Quiet G R) (h1 : SingleResponse G R false) (h : V → Int) (hs : Side G h)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s)
    (T : Nat) (σ : V → V) (d : Int) (hd : ∀ v, h (σ v) = h v + d)
    (hret : Shifted σ s (run R s T)) : d ≤ 0 := by
  obtain ⟨m, hp, hn, v, hv, hvm⟩ := exists_joint_top h s hf hne
  obtain ⟨ep, en⟩ := run_below_const G R hR h1 h hs s m hp hn T
  have hdv := hd v
  cases hv with
  | inl hv => have := ep (σ v) (by rw [(hret v).1]; exact hv); omega
  | inr hv => have := en (σ v) (by rw [(hret v).2]; exact hv); omega

/-! ## The general theorems -/

theorem taxi_lipschitz {V : Type} {G : Graph V} {x y : V → Int} (hA : Axes G x y) :
    Lipschitz G (fun v => x v + y v) ∧ Lipschitz G (fun v => x v - y v) ∧
    Lipschitz G (fun v => -x v + y v) ∧ Lipschitz G (fun v => -x v - y v) := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro u v huv <;> have := hA.taxi u v huv <;> dsimp only <;> omega

/-- **No return after birth from one neighbor.** With `SingleResponse true` no nonempty finite
pattern ever repeats, whether shifted or in place. -/
theorem no_return_of_single_birth {V : Type} (G : Graph V) (x y : V → Int) (hA : Axes G x y)
    (R : (V → Bool) → V → Bool) (hR : Quiet G R) (h1 : SingleResponse G R true)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s) (T : Nat) (hT : 0 < T)
    (σ : V → V) (honto : ∀ w, ∃ v, σ v = w) (a b : Int)
    (hx : ∀ v, x (σ v) = x v + a) (hy : ∀ v, y (σ v) = y v + b) :
    ¬ Shifted σ s (run R s T) := by
  intro hret
  obtain ⟨l1, l2, l3, l4⟩ := taxi_lipschitz hA
  have e1 := side_speed_of_return G R hR h1 x hA.east s hf hne T σ a ⟨honto, hx⟩ hret
  have e2 := side_speed_of_return G R hR h1 _ hA.west s hf hne T σ (-a)
    ⟨honto, fun v => by have := hx v; (try dsimp only); omega⟩ hret
  have e3 := side_speed_of_return G R hR h1 y hA.north s hf hne T σ b ⟨honto, hy⟩ hret
  have e4 := side_speed_of_return G R hR h1 _ hA.south s hf hne T σ (-b)
    ⟨honto, fun v => by have := hy v; (try dsimp only); omega⟩ hret
  have f1 := shift_le_of_return G R hR _ l1 s hf hne T σ (a + b)
    (fun v => by have := hx v; have := hy v; (try dsimp only); omega) hret
  have f2 := shift_le_of_return G R hR _ l2 s hf hne T σ (a - b)
    (fun v => by have := hx v; have := hy v; (try dsimp only); omega) hret
  have f3 := shift_le_of_return G R hR _ l3 s hf hne T σ (-a + b)
    (fun v => by have := hx v; have := hy v; (try dsimp only); omega) hret
  have f4 := shift_le_of_return G R hR _ l4 s hf hne T σ (-a - b)
    (fun v => by have := hx v; have := hy v; (try dsimp only); omega) hret
  omega

/-- **No travelers.** For either response to a single live neighbor, a nonempty finite pattern
that returns after a shift has shift zero along both axes. -/
theorem return_has_zero_shift {V : Type} (G : Graph V) (x y : V → Int) (hA : Axes G x y)
    (R : (V → Bool) → V → Bool) (hR : Quiet G R) (c : Bool) (h1 : SingleResponse G R c)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s) (T : Nat) (hT : 0 < T)
    (σ : V → V) (honto : ∀ w, ∃ v, σ v = w) (a b : Int)
    (hx : ∀ v, x (σ v) = x v + a) (hy : ∀ v, y (σ v) = y v + b)
    (hret : Shifted σ s (run R s T)) : c = false ∧ a = 0 ∧ b = 0 := by
  cases c with
  | true => exact absurd hret (no_return_of_single_birth G x y hA R hR h1 s hf hne T hT σ honto a b hx hy)
  | false =>
    have e1 := shift_nonpos_of_return G R hR h1 x hA.east s hf hne T σ a hx hret
    have e2 := shift_nonpos_of_return G R hR h1 _ hA.west s hf hne T σ (-a)
      (fun v => by have := hx v; (try dsimp only); omega) hret
    have e3 := shift_nonpos_of_return G R hR h1 y hA.north s hf hne T σ b hy hret
    have e4 := shift_nonpos_of_return G R hR h1 _ hA.south s hf hne T σ (-b)
      (fun v => by have := hy v; (try dsimp only); omega) hret
    exact ⟨rfl, by omega, by omega⟩

/-! ## Growth without end -/

theorem eventually_rising {V : Type} (G : Graph V) (x y : V → Int)
    (hx : Side G x) (hy : Side G y)
    (d1 : Lipschitz G (fun v => -x v + y v)) (d2 : Lipschitz G (fun v => -x v - y v))
    (R : (V → Bool) → V → Bool) (hR : Quiet G R) (h1 : SingleResponse G R true)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s) :
    ∃ t a, Rising x (run R s t) a := by
  apply Classical.byContradiction
  intro hnever
  have hnever' : ∀ t, ¬ ∃ a, Rising x (run R s t) a := fun t ⟨a, ha⟩ => hnever ⟨t, a, ha⟩
  obtain ⟨b₀, hb₀⟩ := (rising_or_falling x s hf hne).resolve_left (hnever' 0)
  obtain ⟨m, mp, mn, _⟩ := exists_joint_top (fun v => -x v + y v) s hf hne
  obtain ⟨m', mp', mn', _⟩ := exists_joint_top (fun v => -x v - y v) s hf hne
  -- While the side x falls, the light cone keeps y between two fixed bounds.
  have hbound : ∀ t v, (run R s t).prev v = true → y v ≤ m + b₀ ∧ -y v ≤ m' + b₀ := by
    intro t v hv
    obtain ⟨b, hb, hbt⟩ := falling_since_start G R hR h1 x hx s hf hne b₀ hb₀.1 t (hnever' t)
    have e1 := hb.1.1 v hv
    have e2 := (run_below_add G R hR _ d1 s m mp mn t).1 v hv
    have e3 := (run_below_add G R hR _ d2 s m' mp' mn' t).1 v hv
    dsimp only at e2 e3
    omega
  by_cases hyr : ∃ t a, Rising y (run R s t) a
  · obtain ⟨t, a, ha⟩ := hyr
    -- A rising side y passes the upper bound.
    let k := (m + b₀ - a).toNat + 1
    obtain ⟨⟨_, v, hv, hva⟩, _⟩ := run_rising G R hR h1 y hy s t a ha k
    have := (hbound (t + k + 1) v hv).1
    have hk : (k : Int) = ((m + b₀ - a).toNat : Int) + 1 := by simp [k]
    omega
  · have hyn : ∀ t, ¬ ∃ a, Rising y (run R s t) a := fun t ⟨a, ha⟩ => hyr ⟨t, a, ha⟩
    obtain ⟨c₀, hc₀⟩ := (rising_or_falling y s hf hne).resolve_left (hyn 0)
    -- A falling side y passes the lower bound.
    let k := (c₀ + m' + b₀).toNat + 1
    obtain ⟨b, hb, hbk⟩ := falling_since_start G R hR h1 y hy s hf hne c₀ hc₀.1 k (hyn k)
    obtain ⟨v, hv, hvb⟩ := hb.1.2
    have := (hbound k v hv).2
    have hk : (k : Int) = ((c₀ + m' + b₀).toNat : Int) + 1 := by simp [k]
    omega

/-- **Growth at the speed of light.** With birth from a single neighbor every nonempty finite
pattern ends up with all four sides moving outward by exactly one row per tick, for good. -/
theorem all_sides_grow {V : Type} (G : Graph V) (x y : V → Int) (hA : Axes G x y)
    (R : (V → Bool) → V → Bool) (hR : Quiet G R) (h1 : SingleResponse G R true)
    (s : State V) (hf : FinitePattern s) (hne : Nonempty s) :
    ∃ (t₀ : Nat) (e w n o : Int), ∀ k : Nat,
      Top x (run R s (t₀ + k)).now (e + k) ∧ Top (fun v => -x v) (run R s (t₀ + k)).now (w + k) ∧
      Top y (run R s (t₀ + k)).now (n + k) ∧ Top (fun v => -y v) (run R s (t₀ + k)).now (o + k) := by
  obtain ⟨l1, l2, l3, l4⟩ := taxi_lipschitz hA
  have flip : ∀ {f g : V → Int}, Lipschitz G f → (∀ v, f v = g v) → Lipschitz G g := by
    intro f g hfl he u v huv
    have := hfl u v huv
    rw [he, he] at this
    exact this
  obtain ⟨t1, a1, r1⟩ := eventually_rising G x y hA.east hA.north l3 l4 R hR h1 s hf hne
  obtain ⟨t2, a2, r2⟩ := eventually_rising G (fun v => -x v) y hA.west hA.north
    (flip l1 (fun v => by omega)) (flip l2 (fun v => by omega)) R hR h1 s hf hne
  obtain ⟨t3, a3, r3⟩ := eventually_rising G y x hA.north hA.east
    (flip l2 (fun v => by omega)) (flip l4 (fun v => by omega)) R hR h1 s hf hne
  obtain ⟨t4, a4, r4⟩ := eventually_rising G (fun v => -y v) x hA.south hA.east
    (flip l1 (fun v => by omega)) (flip l3 (fun v => by omega)) R hR h1 s hf hne
  let t := t1 + t2 + t3 + t4
  have late : ∀ {h : V → Int}, Side G h → ∀ t' a, Rising h (run R s t') a → t' ≤ t →
      ∀ k : Nat, Top h (run R s (t + k)).now (a + ((t - t' : Nat) : Int) + k) := by
    intro h hs t' a hr hle k
    have := (run_rising G R hR h1 h hs s t' a hr (t - t' + k)).1
    have e1 : t' + (t - t' + k) = t + k := by omega
    have e2 : a + ((t - t' + k : Nat) : Int) = a + ((t - t' : Nat) : Int) + k := by omega
    rw [e1, e2] at this
    exact this
  exact ⟨t, _, _, _, _, fun k =>
    ⟨late hA.east t1 a1 r1 (by omega) k, late hA.west t2 a2 r2 (by omega) k,
     late hA.north t3 a3 r3 (by omega) k, late hA.south t4 a4 r4 (by omega) k⟩⟩

/-! ## Confined patterns are periodic -/

theorem step_injective {V : Type} (R : (V → Bool) → V → Bool) (s s' : State V)
    (h : step R s = step R s') : s = s' := by
  cases s with
  | mk p q =>
  cases s' with
  | mk p' q' =>
    simp only [step, State.mk.injEq] at h
    obtain ⟨hq, hp⟩ := h
    subst hq
    have : p = p' := by
      funext v
      have := congrFun hp v
      revert this
      cases R q v <;> cases p v <;> cases p' v <;> simp
    rw [this]

theorem run_cancel {V : Type} (R : (V → Bool) → V → Bool) (s : State V) (d : Nat) :
    ∀ i, run R s (i + d) = run R s i → run R s d = s
  | 0, h => by simpa [run] using h
  | i + 1, h => by
    apply run_cancel R s d i
    apply step_injective R
    have e : i + 1 + d = i + d + 1 := by omega
    rw [e] at h
    exact h

theorem pigeonhole : ∀ (N : Nat) (f : Nat → Nat), (∀ i, i ≤ N → f i < N) →
    ∃ i j, i < j ∧ j ≤ N ∧ f i = f j
  | 0, f, h => absurd (h 0 (Nat.le_refl 0)) (Nat.not_lt_zero _)
  | N + 1, f, h => by
    by_cases hex : ∃ i, i ≤ N ∧ f i = f (N + 1)
    · obtain ⟨i, hi, he⟩ := hex
      exact ⟨i, N + 1, by omega, Nat.le_refl _, he⟩
    · have hne : ∀ i, i ≤ N → f i ≠ f (N + 1) := fun i hi he => hex ⟨i, hi, he⟩
      have hlast := h (N + 1) (Nat.le_refl _)
      obtain ⟨i, j, hij, hj, he⟩ := pigeonhole N (fun i => if f i = N then f (N + 1) else f i) (by
        intro i hi
        have h1 := h i (by omega)
        have h2 := hne i hi
        by_cases hc : f i = N
        · simp only [hc, ite_true]
          omega
        · simp only [hc, ite_false]
          omega)
      refine ⟨i, j, hij, by omega, ?_⟩
      have h1 := hne i (by omega)
      have h2 := hne j hj
      by_cases hc : f i = N <;> by_cases hd : f j = N <;> simp only [hc, hd, ite_true, ite_false] at he <;> omega

/-- The two bits of every listed cell, packed into one number. -/
def code {V : Type} (s : State V) : List V → Nat
  | [] => 0
  | v :: L => (s.prev v).toNat + 2 * (s.now v).toNat + 4 * code s L

theorem code_lt {V : Type} (s : State V) : ∀ L : List V, code s L < 4 ^ L.length
  | [] => by simp [code]
  | v :: L => by
    have ih := code_lt s L
    have h1 := Bool.toNat_le (s.prev v)
    have h2 := Bool.toNat_le (s.now v)
    simp only [code, List.length_cons, Nat.pow_succ]
    omega

theorem code_agree {V : Type} (s s' : State V) : ∀ L : List V, code s L = code s' L →
    ∀ v, v ∈ L → s.prev v = s'.prev v ∧ s.now v = s'.now v
  | [], _, v, hv => by cases hv
  | w :: L, h, v, hv => by
    simp only [code] at h
    have h1 := Bool.toNat_le (s.prev w)
    have h2 := Bool.toNat_le (s.now w)
    have h3 := Bool.toNat_le (s'.prev w)
    have h4 := Bool.toNat_le (s'.now w)
    have hp : (s.prev w).toNat = (s'.prev w).toNat := by omega
    have hn : (s.now w).toNat = (s'.now w).toNat := by omega
    have hL : code s L = code s' L := by omega
    cases hv with
    | head =>
      revert hp hn
      cases s.prev w <;> cases s'.prev w <;> cases s.now w <;> cases s'.now w <;> simp
    | tail _ hv => exact code_agree s s' L hL v hv

/-- A run that never leaves a finite list of cells is exactly periodic from the start. -/
theorem periodic_of_confined {V : Type} (R : (V → Bool) → V → Bool) (s : State V) (L : List V)
    (hL : ∀ t v, (run R s t).prev v = true ∨ (run R s t).now v = true → v ∈ L) :
    ∃ T, 0 < T ∧ T ≤ 4 ^ L.length ∧ run R s T = s := by
  obtain ⟨i, j, hij, hj, he⟩ := pigeonhole (4 ^ L.length) (fun t => code (run R s t) L)
    (fun t _ => code_lt _ L)
  refine ⟨j - i, by omega, by omega, ?_⟩
  apply run_cancel R s (j - i) i
  have e : i + (j - i) = j := by omega
  rw [e]
  have key : ∀ v, (run R s j).prev v = (run R s i).prev v ∧ (run R s j).now v = (run R s i).now v := by
    intro v
    by_cases hv : v ∈ L
    · have := code_agree _ _ L he v hv
      exact ⟨this.1.symm, this.2.symm⟩
    · have dead : ∀ t, (run R s t).prev v = false ∧ (run R s t).now v = false := by
        intro t
        constructor
        · cases hq : (run R s t).prev v with
          | false => rfl
          | true => exact absurd (hL t v (Or.inl hq)) hv
        · cases hq : (run R s t).now v with
          | false => rfl
          | true => exact absurd (hL t v (Or.inr hq)) hv
      rw [(dead j).1, (dead j).2, (dead i).1, (dead i).2]
      exact ⟨rfl, rfl⟩
  cases hi : run R s i with
  | mk p q =>
  cases hj' : run R s j with
  | mk p' q' =>
    rw [hi, hj'] at key
    have hp : p' = p := funext fun v => (key v).1
    have hq : q' = q := funext fun v => (key v).2
    rw [hp, hq]

/-! ## The infinite square grid -/

/-- The infinite square grid. Every cell is linked to its four von Neumann neighbors. -/
def grid : Graph (Int × Int) where
  nbr v := [(v.1 + 1, v.2), (v.1 - 1, v.2), (v.1, v.2 + 1), (v.1, v.2 - 1)]
  nodup v := by
    simp only [List.nodup_cons, List.mem_cons, Prod.mk.injEq, List.not_mem_nil, List.nodup_nil,
      or_false, not_or, not_and, not_false_eq_true, and_true]
    refine ⟨⟨?_, ?_, ?_⟩, ⟨?_, ?_⟩, ?_⟩ <;> intros <;> omega
  symm u v h := by
    obtain ⟨a, b⟩ := u
    obtain ⟨c, d⟩ := v
    simp only [List.mem_cons, Prod.mk.injEq, List.not_mem_nil, or_false] at h ⊢
    omega
  loopless v h := by
    obtain ⟨c, d⟩ := v
    simp only [List.mem_cons, Prod.mk.injEq, List.not_mem_nil, or_false] at h
    omega

theorem mem_grid_nbr (a b c d : Int) : ((a, b) : Int × Int) ∈ grid.nbr (c, d) ↔
    (a = c + 1 ∧ b = d) ∨ (a = c - 1 ∧ b = d) ∨ (a = c ∧ b = d + 1) ∨ (a = c ∧ b = d - 1) := by
  simp [grid]

theorem grid_axes : Axes grid (fun v => v.1) (fun v => v.2) := by
  constructor
  · refine ⟨?_, ?_, ?_⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ h
      rw [mem_grid_nbr] at h
      show a ≤ c + 1
      omega
    · intro ⟨a, b⟩
      exact ⟨(a + 1, b), by simp [grid], rfl⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ ⟨e, f⟩ h1 h2 h3 h4
      rw [mem_grid_nbr] at h1 h2
      simp only [Prod.mk.injEq] at h3 h4 ⊢
      omega
  · refine ⟨?_, ?_, ?_⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ h
      rw [mem_grid_nbr] at h
      show -a ≤ -c + 1
      omega
    · intro ⟨a, b⟩
      exact ⟨(a - 1, b), by simp [grid], by show -(a - 1) = -a + 1; omega⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ ⟨e, f⟩ h1 h2 h3 h4
      rw [mem_grid_nbr] at h1 h2
      simp only [Prod.mk.injEq] at h3 h4 ⊢
      omega
  · refine ⟨?_, ?_, ?_⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ h
      rw [mem_grid_nbr] at h
      show b ≤ d + 1
      omega
    · intro ⟨a, b⟩
      exact ⟨(a, b + 1), by simp [grid], rfl⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ ⟨e, f⟩ h1 h2 h3 h4
      rw [mem_grid_nbr] at h1 h2
      simp only [Prod.mk.injEq] at h3 h4 ⊢
      omega
  · refine ⟨?_, ?_, ?_⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ h
      rw [mem_grid_nbr] at h
      show -b ≤ -d + 1
      omega
    · intro ⟨a, b⟩
      exact ⟨(a, b - 1), by simp [grid], by show -(b - 1) = -b + 1; omega⟩
    · intro ⟨a, b⟩ ⟨c, d⟩ ⟨e, f⟩ h1 h2 h3 h4
      rw [mem_grid_nbr] at h1 h2
      simp only [Prod.mk.injEq] at h3 h4 ⊢
      omega
  · intro ⟨a, b⟩ ⟨c, d⟩ h
    rw [mem_grid_nbr] at h
    show (a - c).natAbs + (b - d).natAbs ≤ 1
    omega

/-- The state `s'` is the state `s` moved by `(a, b)`. -/
def IsTranslate (a b : Int) (s s' : State (Int × Int)) : Prop :=
  ∀ x y : Int, s'.prev (x + a, y + b) = s.prev (x, y) ∧ s'.now (x + a, y + b) = s.now (x, y)

theorem shifted_of_translate {a b : Int} {s s' : State (Int × Int)} (h : IsTranslate a b s s') :
    Shifted (fun v => (v.1 + a, v.2 + b)) s s' := fun v => h v.1 v.2

theorem translate_onto (a b : Int) (w : Int × Int) :
    ∃ v : Int × Int, (fun v : Int × Int => (v.1 + a, v.2 + b)) v = w :=
  ⟨(w.1 - a, w.2 - b), by show (w.1 - a + a, w.2 - b + b) = w; simp⟩

/-- **No traveler under neighbor counts.** On the infinite square grid let
`next v = F (now v) (number of live linked neighbors) XOR previous v` with `F(0,0) = 0`.
If a nonempty finite pattern repeats after `T ≥ 1` ticks moved by `(a, b)`, then `(a, b) = (0, 0)`,
and moreover `F(0,1) = 0`. -/
theorem no_traveler_under_neighbor_counts (F : Bool → Nat → Bool) (hF : F false 0 = false)
    (s : State (Int × Int)) (hf : FinitePattern s) (hne : Nonempty s)
    (T : Nat) (hT : 0 < T) (a b : Int)
    (hret : IsTranslate a b s (run (counting grid F) s T)) :
    F false 1 = false ∧ a = 0 ∧ b = 0 :=
  return_has_zero_shift grid _ _ grid_axes _ (counting_quiet grid F hF) _ (counting_single grid F)
    s hf hne T hT _ (translate_onto a b) a b (fun _ => rfl) (fun _ => rfl) (shifted_of_translate hret)

/-- Birth from one neighbor: every nonempty finite pattern grows on all four sides,
eventually by exactly one row or column per tick. -/
theorem grid_growth (F : Bool → Nat → Bool) (hF : F false 0 = false) (hF1 : F false 1 = true)
    (s : State (Int × Int)) (hf : FinitePattern s) (hne : Nonempty s) :
    ∃ (t₀ : Nat) (e w n o : Int), ∀ k : Nat,
      let q := (run (counting grid F) s (t₀ + k)).now
      Top (fun v => v.1) q (e + k) ∧ Top (fun v => -v.1) q (w + k) ∧
      Top (fun v => v.2) q (n + k) ∧ Top (fun v => -v.2) q (o + k) :=
  all_sides_grow grid _ _ grid_axes _ (counting_quiet grid F hF)
    (hF1 ▸ counting_single grid F) s hf hne

/-- All live cells of both configurations lie in the rectangle `[x₀, x₁] × [y₀, y₁]`. -/
def InBox (x₀ x₁ y₀ y₁ : Int) (s : State (Int × Int)) : Prop :=
  ∀ x y : Int, s.prev (x, y) = true ∨ s.now (x, y) = true →
    x₀ ≤ x ∧ x ≤ x₁ ∧ y₀ ≤ y ∧ y ≤ y₁

/-- No birth from one neighbor: a pattern never leaves a rectangle that contains it. -/
theorem grid_confined (F : Bool → Nat → Bool) (hF : F false 0 = false) (hF1 : F false 1 = false)
    (s : State (Int × Int)) (x₀ x₁ y₀ y₁ : Int) (hb : InBox x₀ x₁ y₀ y₁ s) (t : Nat) :
    InBox x₀ x₁ y₀ y₁ (run (counting grid F) s t) := by
  have hq := counting_quiet grid F hF
  have h1 : SingleResponse grid (counting grid F) false := hF1 ▸ counting_single grid F
  have e := run_below_const grid _ hq h1 _ grid_axes.east s x₁
    (fun v hv => (hb v.1 v.2 (Or.inl hv)).2.1) (fun v hv => (hb v.1 v.2 (Or.inr hv)).2.1) t
  have w := run_below_const grid _ hq h1 _ grid_axes.west s (-x₀)
    (fun v hv => by have := (hb v.1 v.2 (Or.inl hv)).1; (try dsimp only); omega)
    (fun v hv => by have := (hb v.1 v.2 (Or.inr hv)).1; (try dsimp only); omega) t
  have n := run_below_const grid _ hq h1 _ grid_axes.north s y₁
    (fun v hv => (hb v.1 v.2 (Or.inl hv)).2.2.2) (fun v hv => (hb v.1 v.2 (Or.inr hv)).2.2.2) t
  have o := run_below_const grid _ hq h1 _ grid_axes.south s (-y₀)
    (fun v hv => by have := (hb v.1 v.2 (Or.inl hv)).2.2.1; (try dsimp only); omega)
    (fun v hv => by have := (hb v.1 v.2 (Or.inr hv)).2.2.1; (try dsimp only); omega) t
  intro x y hxy
  cases hxy with
  | inl h =>
    have h1 := e.1 (x, y) h
    have h2 := w.1 (x, y) h
    have h3 := n.1 (x, y) h
    have h4 := o.1 (x, y) h
    simp only at h1 h2 h3 h4
    omega
  | inr h =>
    have h1 := e.2 (x, y) h
    have h2 := w.2 (x, y) h
    have h3 := n.2 (x, y) h
    have h4 := o.2 (x, y) h
    simp only at h1 h2 h3 h4
    omega

/-- The cells of a rectangle with `m` columns and `k` rows. -/
def boxCells (x₀ y₀ : Int) (m k : Nat) : List (Int × Int) :=
  (List.range m).flatMap fun i : Nat => (List.range k).map fun j : Nat => (x₀ + (i : Int), y₀ + (j : Int))

theorem mem_boxCells (x₀ y₀ : Int) (m k : Nat) (x y : Int)
    (h1 : x₀ ≤ x) (h2 : x < x₀ + m) (h3 : y₀ ≤ y) (h4 : y < y₀ + k) :
    (x, y) ∈ boxCells x₀ y₀ m k := by
  simp only [boxCells, List.mem_flatMap, List.mem_map, List.mem_range, Prod.mk.injEq]
  exact ⟨(x - x₀).toNat, by omega, (y - y₀).toNat, by omega, by omega, by omega⟩

theorem length_boxCells (x₀ y₀ : Int) (m k : Nat) : (boxCells x₀ y₀ m k).length = m * k := by
  simp [boxCells, List.length_flatMap, List.map_const', List.sum_replicate_nat]

/-- No birth from one neighbor: every pattern in an `m × k` rectangle repeats in place
after at most `4^(m k)` ticks. -/
theorem grid_periodic (F : Bool → Nat → Bool) (hF : F false 0 = false) (hF1 : F false 1 = false)
    (s : State (Int × Int)) (x₀ y₀ : Int) (m k : Nat)
    (hb : InBox x₀ (x₀ + m - 1) y₀ (y₀ + k - 1) s) :
    ∃ T, 0 < T ∧ T ≤ 4 ^ (m * k) ∧ run (counting grid F) s T = s := by
  rw [← length_boxCells x₀ y₀ m k]
  apply periodic_of_confined
  intro t v hv
  have := grid_confined F hF hF1 s _ _ _ _ hb t v.1 v.2 hv
  exact mem_boxCells x₀ y₀ m k v.1 v.2 (by omega) (by omega) (by omega) (by omega)

/-- **What repeats in place.** For `F(0,0) = 0`, a given nonempty finite pattern repeats in place
if and only if `F(0,1) = 0`. The criterion does not depend on the pattern. -/
theorem repeats_in_place_iff (F : Bool → Nat → Bool) (hF : F false 0 = false)
    (s : State (Int × Int)) (hf : FinitePattern s) (hne : Nonempty s) :
    (∃ T, 0 < T ∧ run (counting grid F) s T = s) ↔ F false 1 = false := by
  constructor
  · intro ⟨T, hT, he⟩
    refine (no_traveler_under_neighbor_counts F hF s hf hne T hT 0 0 ?_).1
    intro x y
    rw [he]
    simp
  · intro hF1
    obtain ⟨x₁, a1, b1, _⟩ := exists_joint_top (fun v => v.1) s hf hne
    obtain ⟨x₀, a2, b2, _⟩ := exists_joint_top (fun v => -v.1) s hf hne
    obtain ⟨y₁, a3, b3, _⟩ := exists_joint_top (fun v => v.2) s hf hne
    obtain ⟨y₀, a4, b4, _⟩ := exists_joint_top (fun v => -v.2) s hf hne
    obtain ⟨T, hT, _, he⟩ := grid_periodic F hF hF1 s (-x₀) (-y₀)
      (x₁ + x₀ + 1).toNat (y₁ + y₀ + 1).toNat (by
        intro x y hxy
        cases hxy with
        | inl h =>
          have h1 := a1 (x, y) h
          have h2 := a2 (x, y) h
          have h3 := a3 (x, y) h
          have h4 := a4 (x, y) h
          simp only at h1 h2 h3 h4
          omega
        | inr h =>
          have h1 := b1 (x, y) h
          have h2 := b2 (x, y) h
          have h3 := b3 (x, y) h
          have h4 := b4 (x, y) h
          simp only at h1 h2 h3 h4
          omega)
    exact ⟨T, hT, he⟩

/-! ## Every dimension from two on -/

/-- Move one coordinate by `c`. -/
def bump {d : Nat} (v : Fin d → Int) (i : Fin d) (c : Int) : Fin d → Int :=
  fun j => if j = i then v j + c else v j

theorem bump_same {d : Nat} (v : Fin d → Int) (i : Fin d) (c : Int) : bump v i c i = v i + c := by
  simp [bump]

theorem bump_other {d : Nat} (v : Fin d → Int) (i j : Fin d) (c : Int) (h : j ≠ i) :
    bump v i c j = v j := by
  simp [bump, h]

theorem bump_back {d : Nat} (v : Fin d → Int) (i : Fin d) (c : Int) :
    bump (bump v i c) i (-c) = v := by
  funext j
  by_cases h : j = i
  · subst h
    rw [bump_same, bump_same]
    omega
  · rw [bump_other _ _ _ _ h, bump_other _ _ _ _ h]

theorem bump_inj {d : Nat} (v : Fin d → Int) (i j : Fin d) (c e : Int) (hc : c ≠ 0)
    (h : bump v i c = bump v j e) : i = j ∧ c = e := by
  have hi := congrFun h i
  rw [bump_same] at hi
  by_cases hij : i = j
  · subst hij
    rw [bump_same] at hi
    exact ⟨rfl, by omega⟩
  · rw [bump_other _ _ _ _ hij] at hi
    omega

/-- The neighbors of a cell of the `d`-dimensional grid. -/
def cubeNbr {d : Nat} (v : Fin d → Int) : List (Fin d → Int) :=
  (List.finRange d).flatMap fun i => [bump v i 1, bump v i (-1)]

theorem mem_cubeNbr {d : Nat} (u v : Fin d → Int) :
    u ∈ cubeNbr v ↔ ∃ i c, (c = 1 ∨ c = -1) ∧ u = bump v i c := by
  simp only [cubeNbr, List.mem_flatMap, List.mem_finRange, true_and, List.mem_cons,
    List.not_mem_nil, or_false]
  constructor
  · rintro ⟨i, h | h⟩
    · exact ⟨i, 1, Or.inl rfl, h⟩
    · exact ⟨i, -1, Or.inr rfl, h⟩
  · rintro ⟨i, c, h | h, he⟩
    · exact ⟨i, Or.inl (h ▸ he)⟩
    · exact ⟨i, Or.inr (h ▸ he)⟩

/-- The infinite grid in `d` dimensions with `2 d` links at every cell. -/
def cube (d : Nat) : Graph (Fin d → Int) where
  nbr := cubeNbr
  nodup v := by
    unfold cubeNbr List.Nodup
    rw [List.pairwise_flatMap]
    refine ⟨?_, ?_⟩
    · intro i _
      simp only [List.pairwise_cons, List.mem_cons, List.not_mem_nil, or_false, forall_eq,
        false_implies, implies_true, List.Pairwise.nil, and_true]
      intro h
      have := (bump_inj v i i 1 (-1) (by omega) h).2
      omega
    · refine List.Pairwise.imp ?_ (List.nodup_finRange d)
      intro i j hij u hu w hw he
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hu hw
      rcases hu with hu | hu <;> rcases hw with hw | hw <;> rw [hu, hw] at he <;>
        exact hij (bump_inj v i j _ _ (by omega) he).1
  symm u v h := by
    rw [mem_cubeNbr] at h ⊢
    obtain ⟨i, c, hc, he⟩ := h
    exact ⟨i, -c, by omega, by rw [he, bump_back]⟩
  loopless v h := by
    rw [mem_cubeNbr] at h
    obtain ⟨i, c, hc, he⟩ := h
    have := congrFun he i
    rw [bump_same] at this
    omega

theorem cube_axes (d : Nat) (i j : Fin d) (hij : i ≠ j) :
    Axes (cube d) (fun v => v i) (fun v => v j) := by
  have side : ∀ k : Fin d, ∀ e : Int, (e = 1 ∨ e = -1) → Side (cube d) (fun v => e * v k) := by
    intro k e he
    refine ⟨?_, ?_, ?_⟩
    · intro u v huv
      obtain ⟨l, c, hc, hu⟩ := (mem_cubeNbr u v).mp huv
      have : u k = v k ∨ u k = v k + 1 ∨ u k = v k - 1 := by
        by_cases hk : k = l
        · subst hk
          rw [hu, bump_same]
          omega
        · rw [hu, bump_other _ _ _ _ hk]
          omega
      dsimp only
      rcases he with he | he <;> subst he <;> omega
    · intro v
      refine ⟨bump v k e, (mem_cubeNbr _ _).mpr ⟨k, e, he, rfl⟩, ?_⟩
      try dsimp only
      rw [bump_same]
      rcases he with he | he <;> subst he <;> omega
    · intro w u v hu hv h1 h2
      have key : ∀ z, z ∈ (cube d).nbr w → e * z k < e * w k → z = bump w k (-e) := by
        intro z hz hlt
        obtain ⟨l, c, hc, hzc⟩ := (mem_cubeNbr z w).mp hz
        by_cases hk : k = l
        · subst hk
          rw [hzc, bump_same] at hlt
          have : c = -e := by
            rcases he with he | he <;> rcases hc with hc | hc <;> subst he <;> subst hc <;> omega
          rw [hzc, this]
        · rw [hzc, bump_other _ _ _ _ hk] at hlt
          omega
      rw [key u hu h1, key v hv h2]
  have pos : ∀ k : Fin d, Side (cube d) (fun v => v k) := by
    intro k
    have := side k 1 (Or.inl rfl)
    simpa using this
  have neg : ∀ k : Fin d, Side (cube d) (fun v => -v k) := by
    intro k
    have := side k (-1) (Or.inr rfl)
    simpa using this
  refine ⟨pos i, neg i, pos j, neg j, ?_⟩
  intro u v huv
  obtain ⟨l, c, hc, hu⟩ := (mem_cubeNbr u v).mp huv
  try dsimp only
  by_cases h1 : i = l
  · have h2 : j ≠ l := fun h => hij (h1.trans h.symm)
    subst h1
    rw [hu, bump_same, bump_other _ _ _ _ h2]
    omega
  · by_cases h2 : j = l
    · subst h2
      rw [hu, bump_same, bump_other _ _ _ _ h1]
      omega
    · rw [hu, bump_other _ _ _ _ h1, bump_other _ _ _ _ h2]
      omega

/-- **No traveler in any dimension from two on.** The grid theorem holds on `Z^d` for all `d ≥ 2`. -/
theorem no_traveler_in_dimension (d : Nat) (hd : 2 ≤ d) (F : Bool → Nat → Bool)
    (hF : F false 0 = false) (s : State (Fin d → Int)) (hf : FinitePattern s) (hne : Nonempty s)
    (T : Nat) (hT : 0 < T) (a : Fin d → Int)
    (hret : Shifted (fun v i => v i + a i) s (run (counting (cube d) F) s T)) :
    F false 1 = false ∧ ∀ i, a i = 0 := by
  have onto : ∀ w : Fin d → Int, ∃ v, (fun (v : Fin d → Int) i => v i + a i) v = w := by
    intro w
    refine ⟨fun i => w i - a i, ?_⟩
    funext i
    dsimp only
    omega
  have main : ∀ i j : Fin d, i ≠ j → F false 1 = false ∧ a i = 0 := by
    intro i j hij
    have := return_has_zero_shift (cube d) _ _ (cube_axes d i j hij) _
      (counting_quiet (cube d) F hF) _ (counting_single (cube d) F) s hf hne T hT _ onto (a i) (a j)
      (fun _ => rfl) (fun _ => rfl) hret
    exact ⟨this.1, this.2.1⟩
  have h01 : (⟨0, by omega⟩ : Fin d) ≠ ⟨1, by omega⟩ := by
    intro h
    have := congrArg Fin.val h
    simp at this
  refine ⟨(main _ _ h01).1, ?_⟩
  intro i
  by_cases hi : i = ⟨0, by omega⟩
  · exact (main i ⟨1, by omega⟩ (hi ▸ h01)).2
  · exact (main i ⟨0, by omega⟩ hi).2

/-! ## One dimension is different -/

/-- The infinite path. -/
def line : Graph Int where
  nbr v := [v + 1, v - 1]
  nodup v := by
    simp only [List.nodup_cons, List.mem_cons, List.not_mem_nil, List.nodup_nil, or_false,
      not_false_eq_true, and_true]
    omega
  symm u v h := by
    simp only [List.mem_cons, List.not_mem_nil, or_false] at h ⊢
    omega
  loopless v h := by
    simp only [List.mem_cons, List.not_mem_nil, or_false] at h
    omega

/-- The parity rule: react when the number of live neighbors is odd. -/
def parity (_ : Bool) (n : Nat) : Bool := n % 2 == 1

theorem line_step (s : State Int) (x : Int) :
    (step (counting line parity) s).now x =
      xor (xor (s.now (x + 1)) (s.now (x - 1))) (s.prev x) := by
  simp only [step, counting, liveCount, line, parity, List.countP_cons, List.countP_nil]
  cases s.now (x + 1) <;> cases s.now (x - 1) <;> cases s.prev x <;> rfl

/-- **A traveler in one dimension.** On the infinite path the parity rule carries a single
live cell along by one link per tick, so two dimensions are needed for the theorem above. -/
theorem line_has_traveler (t : Nat) (x : Int) :
    let s : State Int := ⟨fun x => decide (x = 0), fun x => decide (x = 1)⟩
    parity false 0 = false ∧
    (run (counting line parity) s t).prev x = decide (x = t) ∧
    (run (counting line parity) s t).now x = decide (x = t + 1) := by
  intro s
  refine ⟨rfl, ?_⟩
  induction t generalizing x with
  | zero => simp [run, s]
  | succ t ih =>
    refine ⟨?_, ?_⟩
    · have := (ih x).2
      simpa [run, step] using this
    · have h1 := (ih x).1
      have h2 := (ih (x + 1)).2
      have h3 := (ih (x - 1)).2
      show (step (counting line parity) (run (counting line parity) s t)).now x = _
      rw [line_step, h1, h2, h3]
      by_cases c1 : x + 1 = (t : Int) + 1 <;> by_cases c2 : x - 1 = (t : Int) + 1 <;>
        by_cases c3 : x = (t : Int) <;> by_cases c4 : x = ((t + 1 : Nat) : Int) + 1 <;>
        first
        | (exfalso; omega)
        | (first | rw [decide_eq_true c1] | rw [decide_eq_false c1]
           first | rw [decide_eq_true c2] | rw [decide_eq_false c2]
           first | rw [decide_eq_true c3] | rw [decide_eq_false c3]
           first | rw [decide_eq_true c4] | rw [decide_eq_false c4]
           rfl)

end Emergence.SecondOrderTravelers
