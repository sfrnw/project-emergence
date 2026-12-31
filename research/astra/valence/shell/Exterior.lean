import Std

/- Integer part of the bound away from all pentagons.
   Geometry and the finite neighborhood census are external hypotheses. -/
namespace Exterior

theorem sq (k a : Int) (ha : 0 ≤ a) (h : k ≤ -a ∨ a ≤ k) :
    a*a ≤ k*k := by
  rcases h with neg | pos
  · have h1 : a ≤ -k := by omega
    have low := Int.mul_le_mul_of_nonneg_left h1 ha
    have high := Int.mul_le_mul_of_nonneg_right h1 (show 0 ≤ -k by omega)
    rw [Int.neg_mul_neg] at high
    omega
  · have low := Int.mul_le_mul_of_nonneg_left pos ha
    have high := Int.mul_le_mul_of_nonneg_right pos (show 0 ≤ k by omega)
    omega

theorem off34 (k t : Int) (h : k = -50 + 30*t) : 100 ≤ k*k := by
  exact sq k 10 (by decide) (by omega)

theorem off45 (k t : Int) (h : k = -66 + 24*t) : 36 ≤ k*k := by
  exact sq k 6 (by decide) (by omega)

theorem off35 (k t : Int) (h : k = -56 + 24*t) : 64 ≤ k*k := by
  exact sq k 8 (by decide) (by omega)

theorem debit (t f actual upper cost : Int) (cap : actual ≤ upper)
    (bound : 100*(t-actual) + 36*(f-actual) + 64*actual ≤ cost) :
    100*t + 36*f - 72*upper ≤ cost := by omega

theorem target (cost : Int)
    (cases : 486 ≤ cost ∨ 776 ≤ cost ∨ 624 ≤ cost ∨ 496 ≤ cost ∨ 900 ≤ cost) :
    486 ≤ cost ∧ 1440 ≤ 4*cost := by omega

end Exterior

#print axioms Exterior.sq
#print axioms Exterior.off34
#print axioms Exterior.off45
#print axioms Exterior.off35
#print axioms Exterior.debit
#print axioms Exterior.target
