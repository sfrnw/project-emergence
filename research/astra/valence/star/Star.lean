import Std

/- Counts a, b and c denote retained positive neighbors, newly attached
   positives, and attached negatives. The graph supplies this energy formula. -/
namespace Star

def level (a b c : Int) : Int :=
  2 * ((a+b+c-4)*(a+b+c-4) + (4-a) + b+c) + 56*max (a+b) c

theorem screen (a b c : Int) (ha : 0 ≤ a) (hu : a ≤ 4)
    (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 1 ≤ a+b+c)
    (h : 180 * level a b c ≤ 13559) :
    a = 1 ∧ b = 0 ∧ c = 1 := by
  unfold level at h
  have sq : 0 ≤ (a+b+c-4)*(a+b+c-4) := by
    by_cases h0 : 0 ≤ a+b+c-4
    · exact Int.mul_nonneg h0 h0
    · have h1 : 0 ≤ -(a+b+c-4) := by omega
      simpa [Int.neg_mul, Int.mul_neg] using Int.mul_nonneg h1 h1
  have cases : a+b+c-4 = -3 ∨ a+b+c-4 = -2 := by omega
  rcases cases with eq | eq <;> rw [eq] at h <;> omega

theorem candidate : level 1 0 1 = 72 ∧
    180 * (10 * level 1 0 1 + 31) < 10 * 13559 := by decide

end Star

#print axioms Star.screen
#print axioms Star.candidate
