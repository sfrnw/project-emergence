import Std

/- A threshold certificate for a discrete energy landscape.
   Values at the recorded endpoints and peaks are in units of 1/180. -/
namespace TorusCut

inductive Walk {V : Type} (edge : V → V → Prop) (cost : V → Int)
    (level : Int) (a : V) : V → Prop where
  | start : cost a ≤ level → Walk edge cost level a a
  | next {x y : V} : Walk edge cost level a x → edge x y → cost y ≤ level →
      Walk edge cost level a y

theorem lowerByCut {V : Type} {edge : V → V → Prop} {cost : V → Int}
    {a b : V} {peak level : Int} (inside : V → Prop)
    (seed : inside a) (outside : ¬ inside b)
    (closed : ∀ x y, inside x → edge x y → cost y < peak → inside y)
    (walk : Walk edge cost level a b) : peak ≤ level := by
  by_cases h : peak ≤ level
  · exact h
  have membership : ∀ t, Walk edge cost level a t → inside t := by
    intro t ht
    induction ht with
    | start _ => exact seed
    | next _ he hc ih => exact closed _ _ ih he (by omega)
  exact False.elim (outside (membership b walk))

theorem comparison (start : Int) (lo : 3825 ≤ start) (hi : start ≤ 4977) :
    (12960 : Int) < 13559 ∧ 8582 ≤ 13559 - start ∧
    13559 - start ≤ 9734 ∧ 13559 - start < 12960 - 2880 := by
  omega

end TorusCut

#print axioms TorusCut.lowerByCut
#print axioms TorusCut.comparison
