/-
When does a rule of second order run its own history backward?
Lean 4 kernel verification (core library only).
Companion prose proof: mathematics/proofs/when_history_runs_backward.md

A second-order rule determines the next state from the last two by  x (t+1) = Φ (x t) (x (t-1)),
where Φ q is an involution for every q. The rule  next = R(now) XOR previous  is the case
Φ q p = R q XOR p.
-/
import EmergenceProofs.SecondOrderTravelers

namespace Emergence.HistoryReversal

open Emergence.SecondOrderTravelers

variable {S : Type}

/-- Every present state acts on the past by an involution. -/
def Involutive (Φ : S → S → S) : Prop := ∀ q p, Φ q (Φ q p) = p

/-- A history without beginning or end that obeys the rule. -/
def History (Φ : S → S → S) (x : Int → S) : Prop := ∀ t, x (t + 1) = Φ (x t) (x (t - 1))

/-- Two histories that agree at two consecutive times agree at all times. -/
theorem history_unique (Φ : S → S → S) (hΦ : Involutive Φ) (x y : Int → S)
    (hx : History Φ x) (hy : History Φ y) (t₀ : Int) (h0 : x t₀ = y t₀)
    (h1 : x (t₀ + 1) = y (t₀ + 1)) : ∀ t, x t = y t := by
  have up : ∀ k : Nat, x (t₀ + k) = y (t₀ + k) ∧ x (t₀ + k + 1) = y (t₀ + k + 1) := by
    intro k
    induction k with
    | zero => simpa using ⟨h0, h1⟩
    | succ k ih =>
      have e : t₀ + ((k + 1 : Nat) : Int) = t₀ + k + 1 := by omega
      rw [e]
      refine ⟨ih.2, ?_⟩
      have e' : t₀ + (k : Int) + 1 - 1 = t₀ + k := by omega
      rw [hx (t₀ + k + 1), hy (t₀ + k + 1), e', ih.1, ih.2]
  have back : ∀ z : Int → S, History Φ z → ∀ t, z (t - 1) = Φ (z t) (z (t + 1)) := by
    intro z hz t
    rw [hz t, hΦ]
  have down : ∀ k : Nat, x (t₀ - k) = y (t₀ - k) ∧ x (t₀ - k + 1) = y (t₀ - k + 1) := by
    intro k
    induction k with
    | zero => simpa using ⟨h0, h1⟩
    | succ k ih =>
      have e : t₀ - ((k + 1 : Nat) : Int) = t₀ - k - 1 := by omega
      have e' : t₀ - (k : Int) - 1 + 1 = t₀ - k := by omega
      rw [e, e']
      refine ⟨?_, ih.1⟩
      rw [back x hx, back y hy, ih.1, ih.2]
  intro t
  by_cases ht : t₀ ≤ t
  · have := (up (t - t₀).toNat).1
    have e : t₀ + ((t - t₀).toNat : Int) = t := by omega
    rwa [e] at this
  · have := (down (t₀ - t).toNat).1
    have e : t₀ - ((t₀ - t).toNat : Int) = t := by omega
    rwa [e] at this

/-- Read backward and moved in time, a history is again a history. -/
theorem history_reversed (Φ : S → S → S) (hΦ : Involutive Φ) (x : Int → S)
    (hx : History Φ x) (n : Int) : History Φ (fun t => x (n - t)) := by
  intro t
  have h := hx (n - t)
  have e1 : n - (t + 1) = n - t - 1 := by omega
  have e2 : n - (t - 1) = n - t + 1 := by omega
  show x (n - (t + 1)) = Φ (x (n - t)) (x (n - (t - 1)))
  rw [e1, e2, h, hΦ]

/-- The history is its own mirror image, `x (n - t) = x t`. The mirror stands at time `n / 2`. -/
def Mirror (x : Int → S) (n : Int) : Prop := ∀ t, x (n - t) = x t

/-- **Mirror at a tick.** The history runs backward from time `m` if and only if the present state
`x m` leaves the state before it unchanged. -/
theorem mirror_at_tick_iff (Φ : S → S → S) (hΦ : Involutive Φ) (x : Int → S) (hx : History Φ x)
    (m : Int) : Mirror x (2 * m) ↔ Φ (x m) (x (m - 1)) = x (m - 1) := by
  constructor
  · intro h
    have := h (m - 1)
    have e : 2 * m - (m - 1) = m + 1 := by omega
    rw [e, hx m] at this
    exact this
  · intro h
    apply history_unique Φ hΦ _ _ (history_reversed Φ hΦ x hx (2 * m)) hx (m - 1)
    · show x (2 * m - (m - 1)) = x (m - 1)
      have e : 2 * m - (m - 1) = m + 1 := by omega
      rw [e, hx m, h]
    · show x (2 * m - (m - 1 + 1)) = x (m - 1 + 1)
      have e : 2 * m - (m - 1 + 1) = m - 1 + 1 := by omega
      rw [e]

/-- **Mirror between two ticks.** The history runs backward from the middle of the step from `m` to
`m + 1` if and only if these two states are equal. -/
theorem mirror_between_ticks_iff (Φ : S → S → S) (hΦ : Involutive Φ) (x : Int → S)
    (hx : History Φ x) (m : Int) : Mirror x (2 * m + 1) ↔ x (m + 1) = x m := by
  constructor
  · intro h
    have := h m
    have e : 2 * m + 1 - m = m + 1 := by omega
    rwa [e] at this
  · intro h
    apply history_unique Φ hΦ _ _ (history_reversed Φ hΦ x hx (2 * m + 1)) hx m
    · show x (2 * m + 1 - m) = x m
      have e : 2 * m + 1 - m = m + 1 := by omega
      rw [e, h]
    · show x (2 * m + 1 - (m + 1)) = x (m + 1)
      have e : 2 * m + 1 - (m + 1) = m := by omega
      rw [e, h]

/-- **Complete list of causes.** A history contains some pair of consecutive states again in reversed
order if and only if one of its states does not act on its past, or two consecutive states coincide.
In both cases the whole history is its own mirror image. -/
theorem reversed_pair_iff (Φ : S → S → S) (hΦ : Involutive Φ) (x : Int → S) (hx : History Φ x) :
    (∃ s r, x s = x (r + 1) ∧ x (s + 1) = x r) ↔
      (∃ m, Φ (x m) (x (m - 1)) = x (m - 1)) ∨ (∃ m, x (m + 1) = x m) := by
  constructor
  · rintro ⟨s, r, h1, h2⟩
    have hm : Mirror x (s + r + 1) := by
      apply history_unique Φ hΦ _ _ (history_reversed Φ hΦ x hx (s + r + 1)) hx s
      · show x (s + r + 1 - s) = x s
        have e : s + r + 1 - s = r + 1 := by omega
        rw [e, h1]
      · show x (s + r + 1 - (s + 1)) = x (s + 1)
        have e : s + r + 1 - (s + 1) = r := by omega
        rw [e, h2]
    by_cases hp : (s + r + 1) % 2 = 0
    · left
      refine ⟨(s + r + 1) / 2, (mirror_at_tick_iff Φ hΦ x hx _).mp ?_⟩
      have e : 2 * ((s + r + 1) / 2) = s + r + 1 := by omega
      rwa [e]
    · right
      refine ⟨(s + r) / 2, (mirror_between_ticks_iff Φ hΦ x hx _).mp ?_⟩
      have e : 2 * ((s + r) / 2) + 1 = s + r + 1 := by omega
      rwa [e]
  · rintro (⟨m, h⟩ | ⟨m, h⟩)
    · refine ⟨m - 1, m, ?_, ?_⟩
      · rw [hx m, h]
      · have e : m - 1 + 1 = m := by omega
        rw [e]
    · exact ⟨m, m, h.symm, h⟩

/-- **Two mirrors make a period.** If `n` is a mirror, then `n'` is a mirror exactly when the
history repeats after `n' - n` ticks. -/
theorem second_mirror_iff_period (x : Int → S) (n n' : Int) (h : Mirror x n) :
    Mirror x n' ↔ ∀ t, x (t + (n' - n)) = x t := by
  constructor
  · intro h' t
    have h1 := h (n - t)
    have h2 := h' (n - t)
    have e1 : n - (n - t) = t := by omega
    have e2 : n' - (n - t) = t + (n' - n) := by omega
    rw [e1] at h1
    rw [e2] at h2
    rw [h2, ← h1]
  · intro hp t
    have h1 := hp (n - t)
    have e : n - t + (n' - n) = n' - t := by omega
    rw [e] at h1
    rw [h1, h t]

/-! ## The rule  next = R(now) XOR previous -/

variable {V : Type}

/-- The rule written as an action of the present state on the past. -/
def xorRule (R : (V → Bool) → V → Bool) (q p : V → Bool) : V → Bool := fun v => xor (R q v) (p v)

theorem xorRule_involutive (R : (V → Bool) → V → Bool) : Involutive (xorRule R) := by
  intro q p
  funext v
  simp only [xorRule]
  cases R q v <;> cases p v <;> rfl

theorem xorRule_fixes_iff (R : (V → Bool) → V → Bool) (q p : V → Bool) :
    xorRule R q p = p ↔ ∀ v, R q v = false := by
  simp only [funext_iff, xorRule]
  refine forall_congr' fun v => ?_
  cases R q v <;> cases p v <;> simp

/-- For the XOR rule the condition at a tick concerns the present state alone: it must not react. -/
theorem xor_mirror_at_tick_iff (R : (V → Bool) → V → Bool) (x : Int → V → Bool)
    (hx : History (xorRule R) x) (m : Int) : Mirror x (2 * m) ↔ ∀ v, R (x m) v = false := by
  rw [mirror_at_tick_iff _ (xorRule_involutive R) x hx, xorRule_fixes_iff]

/-- Every state extends to a history in both directions, so the statements above are not empty. -/
theorem history_exists (R : (V → Bool) → V → Bool) (p q : V → Bool) :
    ∃ x : Int → V → Bool, History (xorRule R) x ∧ x 0 = p ∧ x 1 = q ∧
      ∀ t : Nat, run R ⟨p, q⟩ t = ⟨x t, x (t + 1)⟩ := by
  let f : Nat → V → Bool := fun t => (run R ⟨p, q⟩ t).prev
  let g : Nat → V → Bool := fun t => (run R ⟨q, p⟩ t).prev
  have fs : ∀ t, f (t + 2) = xorRule R (f (t + 1)) (f t) := fun t => rfl
  have gs : ∀ t, g (t + 2) = xorRule R (g (t + 1)) (g t) := fun t => rfl
  let x : Int → V → Bool := fun t => if 0 ≤ t then f t.toNat else g (1 - t).toNat
  have xpos : ∀ t : Nat, x t = f t := by
    intro t
    have : (0 : Int) ≤ t := by omega
    simp [x, this]
  have xneg : ∀ t : Nat, x (1 - (t : Int)) = g t := by
    intro t
    match t with
    | 0 => exact (xpos 1 : x ((1 : Nat) : Int) = f 1)
    | 1 => exact (xpos 0 : x ((0 : Nat) : Int) = f 0)
    | t + 2 =>
      have h1 : ¬ (0 : Int) ≤ 1 - ((t + 2 : Nat) : Int) := by omega
      have h2 : (1 - (1 - ((t + 2 : Nat) : Int))).toNat = t + 2 := by omega
      simp only [x, h1, ite_false]
      rw [h2]
  refine ⟨x, ?_, xpos 0, xpos 1, ?_⟩
  · intro t
    by_cases ht : 1 ≤ t
    · have e1 : t = (((t - 1).toNat + 1 : Nat) : Int) := by omega
      have h := fs (t - 1).toNat
      have a1 := xpos ((t - 1).toNat + 2)
      have a2 := xpos ((t - 1).toNat + 1)
      have a3 := xpos (t - 1).toNat
      have b1 : (((t - 1).toNat + 2 : Nat) : Int) = t + 1 := by omega
      have b3 : (((t - 1).toNat : Nat) : Int) = t - 1 := by omega
      rw [b1] at a1
      rw [← e1] at a2
      rw [b3] at a3
      rw [a1, a2, a3, h]
    · have h := gs (-t).toNat
      have a1 := xneg ((-t).toNat + 2)
      have a2 := xneg ((-t).toNat + 1)
      have a3 := xneg (-t).toNat
      have b1 : 1 - (((-t).toNat + 2 : Nat) : Int) = t - 1 := by omega
      have b2 : 1 - (((-t).toNat + 1 : Nat) : Int) = t := by omega
      have b3 : 1 - (((-t).toNat : Nat) : Int) = t + 1 := by omega
      rw [b1] at a1
      rw [b2] at a2
      rw [b3] at a3
      rw [a1, a2, a3, h, xorRule_involutive]
  · intro t
    have e1 := xpos t
    have e2 := xpos (t + 1)
    have e : ((t + 1 : Nat) : Int) = (t : Int) + 1 := by omega
    rw [e] at e2
    rw [e1, e2]
    rfl

/-! ## One-sided runs -/

/-- **Reversal at a silent state.** If the present state at tick `m` does not react, the next state
equals the previous one, and the run retraces itself: at every later tick `m + k` it shows the state
of tick `m - k`, as far back as the run goes. In `State` form the two configurations are swapped. -/
theorem run_retraces (R : (V → Bool) → V → Bool) (s : State V) (m : Nat)
    (h : ∀ v, R (run R s m).now v = false) :
    ∀ k, k ≤ m → run R s (m + 1 + k) = ⟨(run R s (m - k)).now, (run R s (m - k)).prev⟩
  | 0, _ => by
    show step R (run R s m) = _
    simp [step, h]
  | k + 1, hk => by
    have ih := run_retraces R s m h k (by omega)
    show step R (run R s (m + 1 + k)) = _
    rw [ih]
    have e : m - k = (m - (k + 1)) + 1 := by omega
    rw [e]
    simp only [step, run, State.mk.injEq, true_and]
    funext v
    cases R (run R s (m - (k + 1))).now v <;> cases (run R s (m - (k + 1))).prev v <;> rfl

/-- **Reversal at an empty state.** Let `F(0,0) = 0`. If the present state at tick `m` is empty, then
the run of the counting rule retraces itself from there on. -/
theorem counting_run_retraces_at_empty (N : V → List V) (F : Bool → Nat → Bool)
    (hF : F false 0 = false) (s : State V) (m : Nat)
    (hempty : ∀ v, (run (fun q v => F (q v) ((N v).countP q)) s m).now v = false) (k : Nat) (hk : k ≤ m) :
    run (fun q v => F (q v) ((N v).countP q)) s (m + 1 + k) =
      ⟨(run (fun q v => F (q v) ((N v).countP q)) s (m - k)).now,
       (run (fun q v => F (q v) ((N v).countP q)) s (m - k)).prev⟩ := by
  apply run_retraces _ s m _ k hk
  intro v
  have : (N v).countP (run (fun q v => F (q v) ((N v).countP q)) s m).now = 0 := by
    rw [List.countP_eq_zero]
    intro u _
    simp [hempty u]
  simp only [hempty v, this, hF]

/-- With birth from one neighbor the empty state is the only finite state that does not react. -/
theorem grid_silent_iff_empty (F : Bool → Nat → Bool) (hF : F false 0 = false)
    (hF1 : F false 1 = true) (q : Int × Int → Bool) (hf : FiniteSupport q) :
    (∀ v, counting grid F q v = false) ↔ ∀ v, q v = false := by
  constructor
  · intro h
    apply Classical.byContradiction
    intro hno
    have hex : ∃ v, q v = true := by
      apply Classical.byContradiction
      intro hq
      apply hno
      intro v
      cases hv : q v with
      | false => rfl
      | true => exact absurd ⟨v, hv⟩ hq
    obtain ⟨a, ha⟩ := exists_top (fun v : Int × Int => v.1) q hf hex
    have hr : Rising (fun v : Int × Int => v.1) ⟨fun _ => false, q⟩ a :=
      ⟨ha, fun v hv => by cases hv⟩
    obtain ⟨⟨_, w, hw, _⟩, _⟩ := step_rising grid _ (counting_quiet grid F hF)
      (hF1 ▸ counting_single grid F) _ grid_axes.east _ a hr
    simp [step, h w] at hw
  · intro h v
    exact counting_quiet grid F hF q v (h v) (fun u _ => h u)

/-- **No second mirror under birth from one neighbor.** On the square grid with `F(0,0) = 0` and
`F(0,1) = 1`, the history of a nonempty finite pattern has at most one mirror. -/
theorem grid_mirror_unique (F : Bool → Nat → Bool) (hF : F false 0 = false) (hF1 : F false 1 = true)
    (x : Int → Int × Int → Bool) (hx : History (xorRule (counting grid F)) x)
    (hf : FiniteSupport (x 0) ∧ FiniteSupport (x 1)) (hne : ∃ v, x 0 v = true ∨ x 1 v = true)
    (n n' : Int) (h : Mirror x n) (h' : Mirror x n') : n = n' := by
  have key : ∀ a b : Int, Mirror x a → Mirror x b → a < b → False := by
    intro a b ha hb hab
    have hper := (second_mirror_iff_period x a b ha).mp hb
    have hrun : ∀ t : Nat, run (counting grid F) ⟨x 0, x 1⟩ t = ⟨x t, x (t + 1)⟩ := by
      intro t
      induction t with
      | zero => rfl
      | succ t ih =>
        show step _ (run _ _ t) = _
        rw [ih]
        have e1 := hx ((t : Int) + 1)
        have e2 : (t : Int) + 1 - 1 = t := by omega
        have e3 : ((t + 1 : Nat) : Int) = (t : Int) + 1 := by omega
        rw [e2] at e1
        rw [e3, e1]
        rfl
    have hrep : run (counting grid F) ⟨x 0, x 1⟩ (b - a).toNat = ⟨x 0, x 1⟩ := by
      rw [hrun]
      have e : (((b - a).toNat : Nat) : Int) = 0 + (b - a) := by omega
      have e' : (0 : Int) + (b - a) + 1 = 1 + (b - a) := by omega
      rw [e, e', hper 0, hper 1]
    have := (repeats_in_place_iff F hF ⟨x 0, x 1⟩ hf hne).mp ⟨_, by omega, hrep⟩
    rw [hF1] at this
    cases this
  apply Classical.byContradiction
  intro hnn
  by_cases hlt : n < n'
  · exact key n n' h h' hlt
  · exact key n' n h' h (by omega)

end Emergence.HistoryReversal
