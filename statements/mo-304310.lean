import Mathlib

/-!
# Transmission of finite projections

Source: https://mathoverflow.net/questions/304310
Credit: @rpinho

Question:
Let `A` be a Baer *-ring, and for `x ∈ A` let `L(x)` denote the left projection of `x`
(the smallest projection satisfying `L(x) x = x`). If `p` is a finite projection in `A`,
is `L(x p)` a finite projection for every `x ∈ A`?

Definitions from the source and standard Baer *-ring conventions (Berberian, *Baer *-Rings*):
* A projection in a unital *-ring `A` (`[Ring A] [StarRing A]`) is a self-adjoint idempotent
  `e * e = e ∧ star e = e`.
* `A` is a Baer *-ring if the right annihilator `{y : A | ∀ s ∈ S, s * y = 0}` of every subset
  `S ⊆ A` is generated as a right ideal `e A` by a projection `e`.
* Projections are ordered by `e ≤ f ↔ e = e * f` (equivalently `e = f * e`), and `l` is the
  left projection `L(y)` of `y` if `l` is the smallest projection with `l * y = y` (which exists
  uniquely for every element in any Baer *-ring).
* As defined in the source, a unital *-ring `R` is finite (directly finite) if `a * a* = 1`
  implies `a* * a = 1`, and a projection `q ∈ A` is finite if the corner *-ring `q A q`
  (elements `a` with `q * a * q = a`, multiplicative identity `q`, and inherited involution)
  is finite.
-/

namespace OMA.S_mo_304310

universe u

/-- An element of a *-ring is a projection if it is idempotent and self-adjoint. -/
def IsProjection {A : Type u} [Ring A] [StarRing A] (e : A) : Prop :=
  e * e = e ∧ star e = e

/-- Standard partial order on projections: `e ≤ f` iff `e = e * f`. -/
def ProjLE {A : Type u} [Mul A] (e f : A) : Prop :=
  e = e * f

/-- `A` is a Baer *-ring if every right annihilator is of the form `e A` for a projection `e`. -/
def IsBaerStarRing (A : Type u) [Ring A] [StarRing A] : Prop :=
  ∀ S : Set A, ∃ e : A, IsProjection e ∧
    {y : A | ∀ s ∈ S, s * y = 0} = Set.range (fun z : A => e * z)

/-- `l` is the left projection `L(y)` of `y`: the smallest projection satisfying `l * y = y`. -/
def IsLeftProjection {A : Type u} [Ring A] [StarRing A] (y l : A) : Prop :=
  IsProjection l ∧ l * y = y ∧
    ∀ f : A, IsProjection f → f * y = y → ProjLE l f

/-- A projection `q` is finite if the corner *-ring `q A q` (with unit `q`) satisfies
`a * star a = q → star a * a = q` for every `a ∈ q A q`. -/
def IsFiniteProjection {A : Type u} [Ring A] [StarRing A] (q : A) : Prop :=
  IsProjection q ∧
    ∀ a : A, q * a * q = a → a * star a = q → star a * a = q

theorem main :
    ∀ (A : Type u) [Ring A] [StarRing A],
      IsBaerStarRing A →
      ∀ p x l : A,
        IsFiniteProjection p →
        IsLeftProjection (x * p) l →
        IsFiniteProjection l := by
  sorry

end OMA.S_mo_304310
