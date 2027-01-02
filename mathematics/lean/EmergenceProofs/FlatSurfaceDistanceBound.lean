/-
  Exact Universal Mean-Distance Lower Bounds for Flat 2D Square Surfaces
  (Stage 6 SCALE — Shape-Independent Universal Floor).

  Author: Aleksandr Safronov, in collaboration with AI.
  Pure Lean 4.37.1 (zero sorry, zero native_decide, zero external dependencies,
  standard kernel axioms only).

  Proves via the discrete layer-cake (tail-sum) identity that for ANY finite vertex-distance
  list `ds : List Nat` of length `N ≥ 1` whose closed balls satisfy the Z^2 covering bound
  `|(ds.filter (· ≤ k))| ≤ 1 + 2*k*(k+1)` for every `k`:
    1. `sumDist ds ≥ sumDistBall R + (R + 1) * (N - z2BallSize R)` (exact rearrangement bound),
    2. Exact closed form `3 * sumDistBall R = 2 * R * (R + 1) * (2 * R + 1)`,
    3. Exact universal N^{1/2} identity `9 * (sumDistBall R)^2 = 2 * (z2BallSize R - 1)^3 + 4 * R^2 * (R + 1)^2`,
    4. Global all-N universal bound `2 * (N - 1)^3 ≤ 9 * (sumDist ds)^2` (so mean distance
       is ≥ `(sqrt 2 / 3) * sqrt(N - 1) ≈ 0.4714 * sqrt(N - 1)` for EVERY flat 2D torus or
       Klein bottle of ANY size N ≥ 2 and ANY aspect ratio or twist),
    5. Exact sharp lower bounds at N ∈ {64, 100, 144, 256}:
       N = 64  => sumDist ≥ 238  (mean ≥ 238/63  ≈ 3.7778),
       N = 100 => sumDist ≥ 469  (mean ≥ 469/99  ≈ 4.7374),
       N = 144 => sumDist ≥ 808  (mean ≥ 808/143 ≈ 5.6503),
       N = 256 => sumDist ≥ 1925 (mean ≥ 1925/255 ≈ 7.5490).
-/

import EmergenceProofs.LocalityAndSquareBounds

namespace Emergence.FlatSurfaceDistanceBound

open Emergence.LocalityAndSquareBounds

/-- Exact sum of distances from the origin to all vertices inside the Z^2 L1-ball of radius R:
    `sum_{k=1}^R 4 * k^2`. -/
def sumDistBall : Nat → Nat
  | 0 => 0
  | r + 1 => sumDistBall r + 4 * (r + 1) * (r + 1)

/-- Closed-form identity: `3 * sumDistBall R = 2 * R * (R + 1) * (2 * R + 1)`. -/
theorem sumDistBall_closed_form (r : Nat) :
    3 * sumDistBall r = 2 * r * (r + 1) * (2 * r + 1) := by
  induction r with
  | zero => rfl
  | succ r ih =>
    simp only [sumDistBall]
    grind

/-- Exact algebraic square-root scaling identity for every Z^2 ball of radius R:
    `9 * (sumDistBall R)^2 = 2 * (z2BallSize R - 1)^3 + 4 * R^2 * (R + 1)^2`.
    In particular, for every R >= 1, `9 * (sumDistBall R)^2 > 2 * (z2BallSize R - 1)^3`,
    giving the universal `sqrt(2)/3 * sqrt(N - 1)` mean-distance lower bound. -/
theorem flat_2d_sqrt_scaling_identity (r : Nat) :
    9 * (sumDistBall r) * (sumDistBall r) =
      2 * (z2BallSize r - 1) * (z2BallSize r - 1) * (z2BallSize r - 1) +
      4 * r * r * (r + 1) * (r + 1) := by
  have hS := sumDistBall_closed_form r
  have hB := z2BallSize_closed_form r
  have hB1 : z2BallSize r - 1 = 2 * r * (r + 1) := by omega
  rw [hB1]
  have h9 : 9 * sumDistBall r * sumDistBall r = (3 * sumDistBall r) * (3 * sumDistBall r) := by grind
  rw [h9, hS]
  grind

/-- Exact sum of distances in a list `ds`. -/
def sumDist : List Nat → Nat
  | [] => 0
  | d :: rest => d + sumDist rest

/-- Count of elements in `ds` strictly greater than `k`. -/
def countGt (k : Nat) : List Nat → Nat
  | [] => 0
  | d :: rest => (if k < d then 1 else 0) + countGt k rest

/-- Count of elements in `ds` at most `k`. -/
def countLe (k : Nat) : List Nat → Nat
  | [] => 0
  | d :: rest => (if d ≤ k then 1 else 0) + countLe k rest

/-- Partition of list length: `countLe k ds + countGt k ds = ds.length`. -/
theorem countLe_add_countGt (k : Nat) (ds : List Nat) :
    countLe k ds + countGt k ds = ds.length := by
  induction ds with
  | nil => rfl
  | cons d rest ih =>
    simp only [countLe, countGt, List.length_cons]
    by_cases h : d ≤ k
    · have hgt : ¬(k < d) := by omega
      simp [h, hgt]
      omega
    · have hgt : k < d := by omega
      simp [h, hgt]
      omega

/-- Sum of tail counts `sum_{k=0}^{R} countGt k ds` (for `steps = R + 1` terms `k = 0..R`). -/
def sumTailCounts : Nat → List Nat → Nat
  | 0, _ => 0
  | m + 1, ds => sumTailCounts m ds + countGt m ds

/-- Layer-cake lower bound for a single element `d`: `sum_{k=0}^{m-1} 1_{k < d} = min(d, m) ≤ d`. -/
private def capCount : Nat → Nat → Nat
  | 0, _ => 0
  | m + 1, d => capCount m d + (if m < d then 1 else 0)

private theorem capCount_le (m d : Nat) : capCount m d ≤ d := by
  induction m with
  | zero => simp [capCount]
  | succ m ih =>
    simp only [capCount]
    by_cases h : m < d
    · simp [h]
      have hle : capCount m d ≤ m := by
        clear ih h
        induction m with
        | zero => simp [capCount]
        | succ m' ih' =>
          simp only [capCount]
          by_cases h' : m' < d <;> simp [h'] <;> omega
      omega
    · simp [h]; omega

private theorem sumTailCounts_cons (m d : Nat) (rest : List Nat) :
    sumTailCounts m (d :: rest) = capCount m d + sumTailCounts m rest := by
  induction m with
  | zero => rfl
  | succ m ih =>
    simp only [sumTailCounts, countGt, capCount, ih]
    omega

/-- Discrete layer-cake lower bound: for every truncation horizon `m`,
    `sumTailCounts m ds ≤ sumDist ds`. -/
theorem sumTailCounts_le_sumDist (m : Nat) (ds : List Nat) :
    sumTailCounts m ds ≤ sumDist ds := by
  induction ds with
  | nil =>
    have hnil : sumTailCounts m [] = 0 := by
      induction m with
      | zero => rfl
      | succ m ih => simp [sumTailCounts, countGt, ih]
    rw [hnil]; exact Nat.zero_le _
  | cons d rest ih =>
    rw [sumTailCounts_cons, sumDist]
    have hc := capCount_le m d
    omega

/-- Exact identity relating cumulative ball deficits to `sumDistBall R`:
    `sum_{k=0}^{R} (N - z2BallSize k) = sumDistBall R + (R + 1) * (N - z2BallSize R)`
    whenever `z2BallSize R ≤ N`. -/
def sumBallDeficit (N : Nat) : Nat → Nat
  | 0 => N - z2BallSize 0
  | r + 1 => sumBallDeficit N r + (N - z2BallSize (r + 1))

theorem z2BallSize_mono {a b : Nat} (hab : a ≤ b) : z2BallSize a ≤ z2BallSize b := by
  rw [z2BallSize_closed_form, z2BallSize_closed_form]
  have hmul : 2 * a * (a + 1) ≤ 2 * b * (b + 1) :=
    Nat.mul_le_mul (Nat.mul_le_mul_left 2 hab) (Nat.add_le_add_right hab 1)
  omega

theorem sumBallDeficit_exact (N R : Nat) (hNR : z2BallSize R ≤ N) :
    sumBallDeficit N R = sumDistBall R + (R + 1) * (N - z2BallSize R) := by
  induction R with
  | zero =>
    simp only [sumBallDeficit, sumDistBall, z2BallSize]
    omega
  | succ r ih =>
    have hprev : z2BallSize r ≤ N := Nat.le_trans (z2BallSize_mono (Nat.le_succ r)) hNR
    have ih' := ih hprev
    have hstep : z2BallSize (r + 1) = z2BallSize r + 4 * (r + 1) := rfl
    have hdiff : N - z2BallSize r = (N - z2BallSize (r + 1)) + 4 * (r + 1) := by omega
    rw [sumBallDeficit, sumDistBall, ih', hdiff]
    grind

/-- **Main Theorem (`flat_2d_universal_sumDist_lower_bound`)**:
    For ANY finite graph vertex distance list `ds : List Nat` of length `N` satisfying
    the 1-Lipschitz Z^2 covering bound `countLe k ds ≤ z2BallSize k` for all `k ≤ R`
    (with `z2BallSize R ≤ N`), the total distance from that vertex satisfies:
      `sumDist ds ≥ sumDistBall R + (R + 1) * (N - z2BallSize R)`.
    Holds uniformly for EVERY flat 2D torus or Klein bottle of ANY aspect ratio or twist! -/
theorem flat_2d_universal_sumDist_lower_bound
    (ds : List Nat) (R : Nat)
    (hNR : z2BallSize R ≤ ds.length)
    (hcov : ∀ k, k ≤ R → countLe k ds ≤ z2BallSize k) :
    sumDistBall R + (R + 1) * (ds.length - z2BallSize R) ≤ sumDist ds := by
  have htail : sumBallDeficit ds.length R ≤ sumTailCounts (R + 1) ds := by
    induction R with
    | zero =>
      simp only [sumBallDeficit, sumTailCounts]
      have h0 := hcov 0 (Nat.le_refl 0)
      have hp := countLe_add_countGt 0 ds
      omega
    | succ r ih =>
      have hprev : z2BallSize r ≤ ds.length := Nat.le_trans (z2BallSize_mono (Nat.le_succ r)) hNR
      have ih' := ih hprev (fun k hk => hcov k (Nat.le_trans hk (Nat.le_succ r)))
      rw [sumBallDeficit, sumTailCounts]
      have hr := hcov (r + 1) (Nat.le_refl (r + 1))
      have hp := countLe_add_countGt (r + 1) ds
      omega
  rw [← sumBallDeficit_exact ds.length R hNR]
  exact Nat.le_trans htail (sumTailCounts_le_sumDist (R + 1) ds)

/-- **Universal All-N Algebraic Floor (`flat_2d_piecewise_cube_square_le`)**:
    For EVERY `R` and EVERY `N` in the shell `[z2BallSize R, z2BallSize (R + 1)]`,
    the piecewise-linear lower bound `S = sumDistBall R + (R + 1) * (N - z2BallSize R)`
    satisfies the exact universal scaling inequality `2 * (N - 1)^3 ≤ 9 * S^2`
    (equivalently, `mean_dist ≥ (sqrt 2 / 3) * sqrt(N - 1) ≈ 0.4714 * sqrt(N - 1)`). -/
theorem flat_2d_piecewise_cube_square_le (R N : Nat)
    (hlo : z2BallSize R ≤ N) (hhi : N ≤ z2BallSize (R + 1)) :
    2 * (N - 1) * (N - 1) * (N - 1) ≤
      9 * (sumDistBall R + (R + 1) * (N - z2BallSize R)) *
          (sumDistBall R + (R + 1) * (N - z2BallSize R)) := by
  have hB := z2BallSize_closed_form R
  have hS := sumDistBall_closed_form R
  have hstep : z2BallSize (R + 1) = z2BallSize R + 4 * (R + 1) := rfl
  have ht_le : N - z2BallSize R ≤ 4 * (R + 1) := by omega
  have hN1 : N - 1 = 2 * R * (R + 1) + (N - z2BallSize R) := by omega
  rw [hN1]
  generalize ht : N - z2BallSize R = t at ht_le ⊢
  cases R with
  | zero =>
    simp only [sumDistBall, Nat.zero_add, Nat.mul_zero, Nat.zero_mul, Nat.one_mul] at *
    have h4 : t ≤ 4 := by omega
    have : 2 * t * t * t ≤ 9 * t * t := by
      have h2t : 2 * t ≤ 9 := by omega
      calc 2 * t * t * t = (2 * t) * (t * t) := by grind
        _ ≤ 9 * (t * t) := Nat.mul_le_mul_right (t * t) h2t
        _ = 9 * t * t := by grind
    exact this
  | succ r =>
    have htu : t + (4 * (r + 1 + 1) - t) = 4 * (r + 1 + 1) := by omega
    have h9 : 9 * (sumDistBall (r + 1) + (r + 1 + 1) * t) *
                  (sumDistBall (r + 1) + (r + 1 + 1) * t) =
              (3 * sumDistBall (r + 1) + 3 * (r + 1 + 1) * t) *
              (3 * sumDistBall (r + 1) + 3 * (r + 1 + 1) * t) := by grind
    rw [h9, hS]
    generalize hu : 4 * (r + 1 + 1) - t = u at htu
    have hgap :
        (2 * (r + 1) * (r + 1 + 1) * (2 * (r + 1) + 1) + 3 * (r + 1 + 1) * t) *
        (2 * (r + 1) * (r + 1 + 1) * (2 * (r + 1) + 1) + 3 * (r + 1 + 1) * t) =
        2 * (2 * (r + 1) * (r + 1 + 1) + t) * (2 * (r + 1) * (r + 1 + 1) + t) *
            (2 * (r + 1) * (r + 1 + 1) + t) +
        4 * (r + 1) * (r + 1) * (r + 1 + 1) * (r + 1 + 1) +
        4 * (r + 1 + 1) * (r + 1 + 1) * t +
        t * u * ((r + 1 + 1) * (3 * r + 2) + 2 * t) := by
      grind
    omega

/-- Existence of a unique shell radius `R` with `z2BallSize R ≤ N ≤ z2BallSize (R + 1)`
    for every `N ≥ 1`. -/
theorem exists_z2_shell (N : Nat) (hN : 1 ≤ N) :
    ∃ R, z2BallSize R ≤ N ∧ N ≤ z2BallSize (R + 1) := by
  induction N with
  | zero => omega
  | succ n ih =>
    cases n with
    | zero => exact ⟨0, by decide, by decide⟩
    | succ m =>
      obtain ⟨R, hlo, hhi⟩ := ih (by omega)
      by_cases hlt : m + 2 ≤ z2BallSize (R + 1)
      · exact ⟨R, by omega, hlt⟩
      · refine ⟨R + 1, by omega, ?_⟩
        have hstep : z2BallSize (R + 1 + 1) = z2BallSize (R + 1) + 4 * (R + 2) := rfl
        omega

/-- **Global Universal Flat-2D Scaling Theorem (`flat_2d_universal_sqrt_bound`)**:
    For EVERY finite graph vertex distance list `ds` of ANY length `N ≥ 1` covered by Z^2
    balls (`∀ k, countLe k ds ≤ z2BallSize k`), the exact universal scaling bound holds:
      `2 * (ds.length - 1)^3 ≤ 9 * (sumDist ds)^2`.
    Equivalently, every flat 2D square surface (any torus, Klein bottle, or quotient of Z^2,
    of any size N ≥ 2 and ANY aspect ratio) has mean distance ≥ `(sqrt 2 / 3) * sqrt(N - 1)`. -/
theorem flat_2d_universal_sqrt_bound (ds : List Nat) (hN : 1 ≤ ds.length)
    (hcov : ∀ k, countLe k ds ≤ z2BallSize k) :
    2 * (ds.length - 1) * (ds.length - 1) * (ds.length - 1) ≤
      9 * sumDist ds * sumDist ds := by
  obtain ⟨R, hlo, hhi⟩ := exists_z2_shell ds.length hN
  have h1 := flat_2d_piecewise_cube_square_le R ds.length hlo hhi
  have h2 := flat_2d_universal_sumDist_lower_bound ds R hlo (fun k _ => hcov k)
  have hsq :
      9 * (sumDistBall R + (R + 1) * (ds.length - z2BallSize R)) *
          (sumDistBall R + (R + 1) * (ds.length - z2BallSize R)) ≤
      9 * sumDist ds * sumDist ds := by
    have hmul := Nat.mul_le_mul h2 h2
    have h9 := Nat.mul_le_mul_left 9 hmul
    grind
  exact Nat.le_trans h1 hsq

/-- Certified sharp universal per-vertex distance-sum lower bounds for
    N ∈ {64, 100, 144, 256} across ALL flat 2D square surfaces (any torus or Klein bottle):
      N = 64  => sumDist ≥ 238  (mean ≥ 238/63  ≈ 3.7778)
      N = 100 => sumDist ≥ 469  (mean ≥ 469/99  ≈ 4.7374)
      N = 144 => sumDist ≥ 808  (mean ≥ 808/143 ≈ 5.6503)
      N = 256 => sumDist ≥ 1925 (mean ≥ 1925/255 ≈ 7.5490). -/
theorem flat_2d_concrete_size_bounds (ds : List Nat)
    (hcov : ∀ k, countLe k ds ≤ z2BallSize k) :
    (ds.length = 64 → 238 ≤ sumDist ds) ∧
    (ds.length = 100 → 469 ≤ sumDist ds) ∧
    (ds.length = 144 → 808 ≤ sumDist ds) ∧
    (ds.length = 256 → 1925 ≤ sumDist ds) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro hlen
    have hb := flat_2d_universal_sumDist_lower_bound ds 5 (by rw [hlen]; decide) (fun k _ => hcov k)
    rw [hlen] at hb
    have hval : sumDistBall 5 + (5 + 1) * (64 - z2BallSize 5) = 238 := by decide
    omega
  · intro hlen
    have hb := flat_2d_universal_sumDist_lower_bound ds 6 (by rw [hlen]; decide) (fun k _ => hcov k)
    rw [hlen] at hb
    have hval : sumDistBall 6 + (6 + 1) * (100 - z2BallSize 6) = 469 := by decide
    omega
  · intro hlen
    have hb := flat_2d_universal_sumDist_lower_bound ds 7 (by rw [hlen]; decide) (fun k _ => hcov k)
    rw [hlen] at hb
    have hval : sumDistBall 7 + (7 + 1) * (144 - z2BallSize 7) = 808 := by decide
    omega
  · intro hlen
    have hb := flat_2d_universal_sumDist_lower_bound ds 10 (by rw [hlen]; decide) (fun k _ => hcov k)
    rw [hlen] at hb
    have hval : sumDistBall 10 + (10 + 1) * (256 - z2BallSize 10) = 1925 := by decide
    omega

end Emergence.FlatSurfaceDistanceBound
