import Std

/- The counts and the residual inequality are supplied by the graph argument.
   Energies in the arithmetic lemma are doubled to avoid division. -/
namespace Flip

theorem squareNonnegative (t : Int) : 0 ≤ t*t := by
  by_cases h : 0 ≤ t
  · exact Int.mul_nonneg h h
  · have hn : 0 ≤ -t := by omega
    simpa [Int.neg_mul, Int.mul_neg] using Int.mul_nonneg hn hn

theorem unitDeviation (t : Int) : t ≤ t * t := by
  by_cases h : 0 ≤ t
  · by_cases hz : t = 0
    · simp [hz]
    · have h1 : 1 ≤ t := by omega
      have hh := Int.mul_le_mul_of_nonneg_left h1 h
      simpa using hh
  · have hn := squareNonnegative t
    omega

theorem endpoint (x y z r : Int)
    (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z)
    (hr : 0 ≤ r) (hd : 1 ≤ x + y)
    (hb : z = 0 → 4 - x + y ≤ r)
    (upper : (x+y-4)*(x+y-4) + r + 28*(z + max x y) ≤ 36) :
    x = 1 ∧ y = 1 ∧ z = 0 ∧ r = 4 := by
  have hs := squareNonnegative (x + y - 4)
  have he : z = 0 := by omega
  have hb' := hb he
  have cases : x+y-4 = -3 ∨ x+y-4 = -2 := by omega
  rcases cases with h | h <;> rw [h] at upper <;> omega

theorem lower (x y z r : Int)
    (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z)
    (hr : 0 ≤ r) (hd : 1 ≤ x + y)
    (hb : z = 0 → 4 - x + y ≤ r) :
    36 ≤ (x+y-4)*(x+y-4) + r + 28*(z + max x y) := by
  by_cases h : (x+y-4)*(x+y-4) + r + 28*(z + max x y) ≤ 36
  · obtain ⟨rfl, rfl, rfl, rfl⟩ := endpoint x y z r hx hy hz hr hd hb h
    decide
  · omega

end Flip

#print axioms Flip.squareNonnegative
#print axioms Flip.unitDeviation
#print axioms Flip.endpoint
#print axioms Flip.lower
