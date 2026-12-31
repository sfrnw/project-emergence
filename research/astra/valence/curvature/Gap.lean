import Std

/- Arithmetic for the geometric correction. Express curvature in units of 1/120.
   The graph argument supplies the displayed cases and counting hypotheses. -/
namespace Gap

theorem single (k : Int)
    (h : k = 30 ∨ k = 18 ∨ k ≤ -6 ∨ k = 10) :
    36 ≤ k * k := by
  rcases h with h | h | h | h
  · subst k; decide
  · subst k; decide
  · have hs := Int.mul_le_mul_of_nonneg_left (show 6 ≤ -k by omega)
      (show 0 ≤ -k by omega)
    rw [Int.neg_mul_neg] at hs
    omega
  · subst k; decide

theorem incidentThree (k t : Int)
    (low : -50 + 30*t ≤ k) (high : k ≤ -50 + 30*t + 15) :
    k ≤ -5 ∨ 10 ≤ k := by omega

theorem incidentFive (k t : Int) (ht : t ≤ 2)
    (high : k ≤ -66 + 24*t + 15) : k ≤ -3 := by omega

theorem away (k t : Int)
    (cost : k = -50 + 30*t ∨ k = -56 + 24*t ∨ k = -66 + 24*t) :
    k ≤ -6 ∨ 6 ≤ k := by omega

theorem four (m edges : Nat) (count : 3*m ≤ 2*edges) (hm : m ≤ 4) :
    36 ≤ (4-m+edges)*9 := by omega

end Gap

#print axioms Gap.single
#print axioms Gap.incidentThree
#print axioms Gap.incidentFive
#print axioms Gap.away
#print axioms Gap.four
