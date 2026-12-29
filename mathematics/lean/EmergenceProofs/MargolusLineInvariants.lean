/-
Exact Diagonal Line-Momentum Invariants and Cartesian-Envelope Confinement
in the Margolus-Partitioned Elastic Block Gas (`EXP-020`, `EXP-020b`, `EXP-020c`, Stage 4 TIME).
Lean 4 kernel verification (zero sorry, zero external dependencies).
Companion prose proof: mathematics/proofs/margolus_gas_line_invariants.md
-/

namespace Emergence.MargolusLineInvariants

/-- 2x2 Margolus block state `(a, b, d, e)` corresponding to:
    `a` = top-left `(r0, c0)`, `b` = top-right `(r0, c0 + 1)`,
    `d` = bottom-left `(r0 + 1, c0)`, `e` = bottom-right `(r0 + 1, c0 + 1)`. -/
abbrev Block2x2 := Bool × Bool × Bool × Bool

def b2i (x : Bool) : Int := if x then 1 else 0

def blockMass (s : Block2x2) : Int :=
  let (a, b, d, e) := s
  b2i a + b2i b + b2i d + b2i e

/-- Margolus elastic block gas involution Phi on a 2x2 block:
    - Diagonal collision `(1, 0; 0, 1) <-> (0, 1; 1, 0)` scatters 90 degrees (`(d, a, e, b)`).
    - All other 14 block states execute the 180-degree free-shift swap `(e, d, b, a)`. -/
def margolusGasBlock (s : Block2x2) : Block2x2 :=
  let (a, b, d, e) := s
  if (a == true && b == false && d == false && e == true) ||
     (a == false && b == true && d == true && e == false) then
    (d, a, e, b)
  else
    (e, d, b, a)

/-- Exact local involutivity: `Phi(Phi(s)) = s` across all 16 block configurations. -/
theorem margolusGasBlock_involutive (s : Block2x2) :
    margolusGasBlock (margolusGasBlock s) = s := by
  rcases s with ⟨a, b, d, e⟩
  cases a <;> cases b <;> cases d <;> cases e <;> decide

/-- Exact local particle-number conservation across all 16 block configurations. -/
theorem margolusGasBlock_conserves_mass (s : Block2x2) :
    blockMass (margolusGasBlock s) = blockMass s := by
  rcases s with ⟨a, b, d, e⟩
  cases a <;> cases b <;> cases d <;> cases e <;> decide

/-- Proposition 1 (Main-Diagonal Line Momentum):
    Under the partition shift `t -> t + 1`, top-left `(r0, c0)` changes relative parity
    from `(0,0)` to `(1,1)` and bottom-right `(r0+1, c0+1)` from `(1,1)` to `(0,0)`.
    Therefore the block's directed contribution to `P_-(u)` changes from `a - e` to `e' - a'`.
    We prove `e' - a' = a - e` identically on all 16 block states. -/
theorem margolusGasBlock_conserves_main_diag_momentum (s : Block2x2) :
    let (a, _, _, e) := s
    let (a', _, _, e') := margolusGasBlock s
    b2i e' - b2i a' = b2i a - b2i e := by
  rcases s with ⟨a, b, d, e⟩
  cases a <;> cases b <;> cases d <;> cases e <;> decide

/-- Proposition 1 (Anti-Diagonal Line Momentum):
    Under the partition shift `t -> t + 1`, top-right `(r0, c0+1)` changes relative parity
    from `(0,1)` to `(1,0)` and bottom-left `(r0+1, c0)` from `(1,0)` to `(0,1)`.
    Therefore the block's directed contribution to `P_+(v)` changes from `b - d` to `d' - b'`.
    We prove `d' - b' = b - d` identically on all 16 block states. -/
theorem margolusGasBlock_conserves_anti_diag_momentum (s : Block2x2) :
    let (_, b, d, _) := s
    let (_, b', d', _) := margolusGasBlock s
    b2i d' - b2i b' = b2i b - b2i d := by
  rcases s with ⟨a, b, d, e⟩
  cases a <;> cases b <;> cases d <;> cases e <;> decide

/-- Integer interval membership `x ∈ [lo, hi)`. -/
def inInterval (x lo hi : Int) : Prop := lo ≤ x ∧ x < hi

/-- Proposition 2 (Exact Cartesian-Envelope Invariance for Arbitrary Rectangular Droplets):
    Let `I = [rMin, rMax)` and `J = [cMin, cMax)` be any integer intervals, `t ∈ Z` any step,
    and `(r0, c0) ∈ Z^2` any 2x2 block anchor. If every occupied site of `s = (a, b, d, e)`
    lies in its ballistic channel rectangle at tick `t`:
      - `a = true` at `(r0, c0)` (parity `(0,0) = ++`): `r0 ∈ I + t` and `c0 ∈ J + t`,
      - `b = true` at `(r0, c0+1)` (parity `(0,1) = +-`): `r0 ∈ I + t` and `c0 + 1 ∈ J - t`,
      - `d = true` at `(r0+1, c0)` (parity `(1,0) = -+`): `r0 + 1 ∈ I - t` and `c0 ∈ J + t`,
      - `e = true` at `(r0+1, c0+1)` (parity `(1,1) = --`): `r0 + 1 ∈ I - t` and `c0 + 1 ∈ J - t`,
    then every occupied site of `Phi(s) = (a', b', d', e')` lies in its shifted ballistic
    channel rectangle at tick `t + 1` (with swapped block-relative parities):
      - `a' = true` at `(r0, c0)` (now `--`): `r0 ∈ I - (t + 1)` and `c0 ∈ J - (t + 1)`,
      - `b' = true` at `(r0, c0+1)` (now `-+`): `r0 ∈ I - (t + 1)` and `c0 + 1 ∈ J + (t + 1)`,
      - `d' = true` at `(r0+1, c0)` (now `+-`): `r0 + 1 ∈ I + (t + 1)` and `c0 ∈ J - (t + 1)`,
      - `e' = true` at `(r0+1, c0+1)` (now `++`): `r0 + 1 ∈ I + (t + 1)` and `c0 + 1 ∈ J + (t + 1)`.
    Proved universally for ALL integers `(rMin, rMax, cMin, cMax, t, r0, c0)` and ALL 16 states! -/
theorem margolusGasBlock_preserves_cartesian_envelope
    (rMin rMax cMin cMax t r0 c0 : Int) (s : Block2x2)
    (ha : s.1 = true → inInterval r0 (rMin + t) (rMax + t) ∧ inInterval c0 (cMin + t) (cMax + t))
    (hb : s.2.1 = true → inInterval r0 (rMin + t) (rMax + t) ∧ inInterval (c0 + 1) (cMin - t) (cMax - t))
    (hd : s.2.2.1 = true → inInterval (r0 + 1) (rMin - t) (rMax - t) ∧ inInterval c0 (cMin + t) (cMax + t))
    (he : s.2.2.2 = true → inInterval (r0 + 1) (rMin - t) (rMax - t) ∧ inInterval (c0 + 1) (cMin - t) (cMax - t)) :
    let s' := margolusGasBlock s
    (s'.1 = true → inInterval r0 (rMin - (t + 1)) (rMax - (t + 1)) ∧ inInterval c0 (cMin - (t + 1)) (cMax - (t + 1))) ∧
    (s'.2.1 = true → inInterval r0 (rMin - (t + 1)) (rMax - (t + 1)) ∧ inInterval (c0 + 1) (cMin + (t + 1)) (cMax + (t + 1))) ∧
    (s'.2.2.1 = true → inInterval (r0 + 1) (rMin + (t + 1)) (rMax + (t + 1)) ∧ inInterval c0 (cMin - (t + 1)) (cMax - (t + 1))) ∧
    (s'.2.2.2 = true → inInterval (r0 + 1) (rMin + (t + 1)) (rMax + (t + 1)) ∧ inInterval (c0 + 1) (cMin + (t + 1)) (cMax + (t + 1))) := by
  rcases s with ⟨a, b, d, e⟩
  cases a <;> cases b <;> cases d <;> cases e <;>
    simp [margolusGasBlock, inInterval] at ha hb hd he ⊢ <;>
    omega

end Emergence.MargolusLineInvariants
