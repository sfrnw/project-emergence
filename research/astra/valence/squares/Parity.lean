import Std

/- Arithmetic consequences only. The table of cases and the link graphs
   that give even sums are justified separately. -/
namespace Parity

theorem exterior (base extra : Int) (lower : 486 ≤ base) (miss : 288 ≤ extra)
    (budget : base + extra < 720) : False := by omega

theorem first (neighbors3 neighbors4 : Nat)
    (total : neighbors3 + neighbors4 = 5)
    (available : neighbors3 ≤ 2)
    (even : 0 < neighbors4 → ∃ z : Nat, 3 + 2 + 2 + 2 = 2*z) : False := by
  obtain ⟨z, hz⟩ := even (by omega)
  omega

theorem second (z : Nat) (even : 2 + 2 + 3 + 3 + 3 = 2*z) : False := by omega

theorem third (links : Nat) (cap : links ≤ 3) (budget : 714 + 72*(3-links) < 720)
    (even : links = 3 → ∃ z : Nat, 2 + 3 + 3 + 2 + 3 = 2*z) : False := by
  obtain ⟨z, hz⟩ := even (by omega)
  omega

end Parity

#print axioms Parity.exterior
#print axioms Parity.first
#print axioms Parity.second
#print axioms Parity.third
