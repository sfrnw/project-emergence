import Std

namespace Balance

theorem interval (m added deleted f : Int) (lo : 0 ≤ f) (hi : f ≤ 4)
    (degree : 4*m + added - deleted + 1 = 4*m + f) :
    added - deleted = f-1 ∧ -1 ≤ added-deleted ∧ added-deleted ≤ 3 := by omega

theorem noAdditions (m deleted f : Int) (lo : 0 ≤ f) (hi : f ≤ 4)
    (degree : 4*m + 0 - deleted + 1 = 4*m + f) :
    deleted ≤ 1 := by
  have bound := interval m 0 deleted f lo hi degree
  omega

end Balance
#print axioms Balance.interval
#print axioms Balance.noAdditions
