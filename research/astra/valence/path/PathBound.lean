import Std

/- A trace records only magnetizations and excesses. The graph argument
   supplies the adjacent crossing bound and the data for the example. -/
namespace PathBound

structure State where
  m : Int
  e : Nat

def Step (a b : State) : Prop :=
  b.m ≥ a.m - 2 ∧
  (a.m = 2 → b.m = 0 → 18 ≤ max a.e b.e)

inductive Below : State → State → Prop where
  | start (a : State) : a.e < 18 → Below a a
  | next {a b c : State} : Below a b → Step b c →
      (∃ k : Int, c.m = 2*k) → c.e < 18 → Below a c

theorem positive {a b : State} (h : Below a b) (ha : 2 ≤ a.m) :
    2 ≤ b.m ∧ b.e < 18 := by
  induction h with
  | start he => exact ⟨ha, he⟩
  | @next b c _ hs hpar he ih =>
    obtain ⟨hm, hb⟩ := ih
    obtain ⟨k, hk⟩ := hpar
    obtain ⟨hd, hp⟩ := hs
    refine ⟨?_, he⟩
    by_cases h : b.m = 2 ∧ c.m = 0
    · have hpeak := hp h.1 h.2
      omega
    · omega

theorem noCrossing {a b : State} (ha : a.m = 2) (hb : b.m = 0) :
    ¬ Below a b := by
  intro h
  have hm := (positive h (by omega)).1
  omega

def twice (d : Int) (toggles frustrated : Nat) : Int :=
  (d-4)*(d-4) + toggles + 28*(frustrated : Int)

def trace : List Int :=
  [twice 4 0 0, twice 3 1 0, twice 2 2 0, twice 1 3 0,
   twice 2 4 1, twice 2 4 1, twice 1 5 0, twice 2 6 0, twice 3 7 0]

theorem peak : trace = [0,2,6,12,36,36,14,10,8] ∧
    trace.foldl max 0 = 36 := by decide

theorem lengthBound (old added moves : Nat)
    (ho : 3 ≤ old) (ha : added = 4) (hm : old + added + 1 ≤ moves) :
    8 ≤ moves := by omega

end PathBound

#print axioms PathBound.positive
#print axioms PathBound.noCrossing
#print axioms PathBound.peak
#print axioms PathBound.lengthBound
