/-! A face count on closed surfaces in which every dot has four links. -/

namespace Handles

/-- Total number of sides beyond four, over a list of faces. -/
def excess (faces : List Int) : Int := (faces.map (· - 4)).sum

theorem excess_eq (faces : List Int) : excess faces = faces.sum - 4 * faces.length := by
  induction faces with
  | nil => rfl
  | cons k rest ih =>
    simp only [excess, List.map_cons, List.sum_cons, List.length_cons] at *
    rw [ih]
    omega

/-- Four links at every dot, two sides at every link. The extra sides equal minus four times the Euler number. -/
theorem flaw_cost (V L : Int) (faces : List Int)
    (degree : 2 * L = 4 * V) (sides : faces.sum = 2 * L) :
    excess faces = -4 * (V - L + faces.length) := by
  rw [excess_eq, sides]
  omega

theorem excess_nonneg (faces : List Int) (h : ∀ k ∈ faces, 4 ≤ k) : 0 ≤ excess faces := by
  induction faces with
  | nil => exact Int.le_refl 0
  | cons k rest ih =>
    have hk := h k (List.mem_cons_self ..)
    have hr := ih (fun j hj => h j (List.mem_cons_of_mem _ hj))
    simp only [excess, List.map_cons, List.sum_cons] at *
    omega

theorem excess_pos (faces : List Int) (h : ∀ k ∈ faces, 4 ≤ k) (k : Int) (hk : k ∈ faces) (big : 4 < k) :
    0 < excess faces := by
  induction faces with
  | nil => cases hk
  | cons j rest ih =>
    have hj := h j (List.mem_cons_self ..)
    have hr : ∀ i ∈ rest, 4 ≤ i := fun i hi => h i (List.mem_cons_of_mem _ hi)
    have base := excess_nonneg rest hr
    simp only [excess, List.map_cons, List.sum_cons] at *
    cases hk with
    | head => omega
    | tail _ hk =>
      have := ih hr hk
      omega

/-- One face with more than four sides forces a negative Euler number. -/
theorem no_local_tear (V L : Int) (faces : List Int)
    (degree : 2 * L = 4 * V) (sides : faces.sum = 2 * L)
    (h : ∀ k ∈ faces, 4 ≤ k) (k : Int) (hk : k ∈ faces) (big : 4 < k) :
    V - L + faces.length < 0 := by
  have a := excess_pos faces h k hk big
  have b := flaw_cost V L faces degree sides
  omega

end Handles

#print axioms Handles.flaw_cost
#print axioms Handles.no_local_tear
