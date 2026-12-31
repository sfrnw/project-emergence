import Std

/- A and B are the indicators for links to the two endpoints of the cut.
   Costs are expressed in units of 1/1440. The structural premises, measured
   prices and uniform path are supplied by the accompanying argument. -/
namespace Forced

theorem endpoints (a b other : Nat) (size : a + b + other = 2)
    (positive : 3 ≤ 2 + a) (negative : 4 ≤ 3 + b) :
    a = 1 ∧ b = 1 ∧ other = 0 := by omega

theorem peak (w h : Nat) (level : 72 ≤ w) (step : 4 ∣ w)
    (penalty : w * 1440 ≤ h)
    (cases : w = 72 → 108144 ≤ h ∨ 108472 ≤ h ∨ h = 107480) :
    107480 ≤ h := by
  by_cases eq : w = 72
  · have c := cases eq
    omega
  · omega

end Forced
#print axioms Forced.endpoints
#print axioms Forced.peak
