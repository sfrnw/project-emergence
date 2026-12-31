import Std

/- Arithmetic of the classification. Grid counts, transport tables and their
   coverage are supplied by the accompanying argument. -/
namespace Cut

theorem labels (sites : Nat) (size : 36 ≤ sites) :
    12 + 5*(2*sites-16) = 10*sites-68 := by omega

theorem nearby (b : Nat) (shells : b = 8+16) :
    12 + 5*(4*b-12) = 432 := by omega

theorem split (da db dx : Int) (far : 6 ≤ db) (adj : db ≤ da + 1)
    (localEdge : da ≤ dx + 1 ∨ db ≤ dx + 1) :
    4 ≤ dx := by omega

theorem period (side k delta : Int) (large : 14 ≤ side)
    (wrap : delta = k * side) (low : -13 ≤ delta) (high : delta ≤ 13) :
    k = 0 := by
  by_cases positive : 1 ≤ k
  · have step := Int.mul_le_mul_of_nonneg_right positive (show 0 ≤ side by omega)
    rw [Int.one_mul] at step
    omega
  by_cases negative : k ≤ -1
  · have step := Int.mul_le_mul_of_nonneg_right negative (show 0 ≤ side by omega)
    rw [Int.neg_one_mul] at step
    omega
  omega

end Cut
#print axioms Cut.labels
#print axioms Cut.nearby
#print axioms Cut.split
#print axioms Cut.period
