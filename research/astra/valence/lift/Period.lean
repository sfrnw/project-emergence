import Std

/- An integer-coordinate calculation for the path lift. Geometric support
   bounds and graph coverage are separate arguments in PROOF.md. -/
namespace Period

theorem noWrap (side turns delta : Int) (large : 8 ≤ side)
    (periodic : delta = turns*side) (low : -7 ≤ delta) (high : delta ≤ 7) :
    turns = 0 := by
  by_cases positive : 1 ≤ turns
  · have step := Int.mul_le_mul_of_nonneg_right positive (show 0 ≤ side by omega)
    rw [Int.one_mul] at step
    omega
  by_cases negative : turns ≤ -1
  · have step := Int.mul_le_mul_of_nonneg_right negative (show 0 ≤ side by omega)
    rw [Int.neg_one_mul] at step
    omega
  omega

theorem shortLift (side a b steps k : Int) (large : 8 ≤ side)
    (a1 : -2 ≤ a) (a2 : a ≤ 2) (b1 : -2 ≤ b) (b2 : b ≤ 2)
    (s1 : -3 ≤ steps) (s2 : steps ≤ 3) (path : a+steps = b+k*side) :
    a+steps = b := by
  have hk := noWrap side k (a+steps-b) large (by omega) (by omega) (by omega)
  rw [hk, Int.zero_mul] at path
  omega

theorem ballEdge (side a b step k : Int) (large : 8 ≤ side)
    (a1 : -3 ≤ a) (a2 : a ≤ 3) (b1 : -3 ≤ b) (b2 : b ≤ 3)
    (s1 : -1 ≤ step) (s2 : step ≤ 1) (path : a+step = b+k*side) :
    a+step = b := by
  have hk := noWrap side k (a+step-b) large (by omega) (by omega) (by omega)
  rw [hk, Int.zero_mul] at path
  omega

end Period
#print axioms Period.noWrap
#print axioms Period.shortLift
#print axioms Period.ballEdge
