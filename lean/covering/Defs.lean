import Mathlib.Data.ZMod.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Int.Interval
import Mathlib.Tactic

open Finset

namespace Alon

/-- The cube `{1, …, n}^d`. -/
def cube (d n : ℕ) : Finset (Fin d → ℤ) := Fintype.piFinset fun _ => Icc 1 (n : ℤ)

/-- `x` is on the straight line through `a` and `b` (used only when `a ≠ b`). -/
def OnLine {d : ℕ} (a b x : Fin d → ℤ) : Prop :=
  ∃ r : ℝ, ∀ i, (x i : ℝ) = a i + r * (b i - a i)

/-- `x` is chosen, or is on a line through two different chosen points. -/
def Covered {d : ℕ} (S : Finset (Fin d → ℤ)) (x : Fin d → ℤ) : Prop :=
  x ∈ S ∨ ∃ a ∈ S, ∃ b ∈ S, a ≠ b ∧ OnLine a b x

/-- `S` is a set of points of the cube that covers the whole cube. -/
def Dominates (d n : ℕ) (S : Finset (Fin d → ℤ)) : Prop :=
  S ⊆ cube d n ∧ ∀ x ∈ cube d n, Covered S x

/-- The fewest points that cover the cube. -/
noncomputable def t (n d : ℕ) : ℕ := sInf {k | ∃ S, Dominates d n S ∧ S.card = k}

theorem mem_cube {d n : ℕ} {x : Fin d → ℤ} : x ∈ cube d n ↔ ∀ i, 1 ≤ x i ∧ x i ≤ n := by
  simp [cube]

theorem t_le {d n : ℕ} {S : Finset (Fin d → ℤ)} (h : Dominates d n S) : t n d ≤ S.card :=
  Nat.sInf_le ⟨S, h, rfl⟩

theorem card_cube (d n : ℕ) : (cube d n).card = n ^ d := by simp [cube]

theorem t_le_pow (n d : ℕ) : t n d ≤ n ^ d := by
  have h := t_le (d := d) (n := n) (S := cube d n) ⟨Subset.refl _, fun _ hq => Or.inl hq⟩
  rwa [card_cube] at h

theorem Covered.mono {d : ℕ} {S T : Finset (Fin d → ℤ)} (h : S ⊆ T) {x : Fin d → ℤ}
    (hx : Covered S x) : Covered T x := by
  rcases hx with hx | ⟨a, ha, b, hb, hab, hl⟩
  · exact Or.inl (h hx)
  · exact Or.inr ⟨a, h ha, b, h hb, hab, hl⟩

/-- Two different chosen points on the line `x + ℤ v` cover `x`. -/
theorem covered_of_times {d : ℕ} {S : Finset (Fin d → ℤ)} {x v : Fin d → ℤ} {t₁ t₂ : ℤ}
    (ht : t₁ ≠ t₂) (hv : v ≠ 0) (h1 : (fun i => x i + t₁ * v i) ∈ S)
    (h2 : (fun i => x i + t₂ * v i) ∈ S) : Covered S x := by
  refine Or.inr ⟨_, h1, _, h2, ?_, ?_⟩
  · intro h
    apply hv
    funext i
    have := congrFun h i
    have h3 : (t₁ - t₂) * v i = 0 := by linarith
    rcases mul_eq_zero.mp h3 with h4 | h4
    · exact absurd (sub_eq_zero.mp h4) ht
    · simpa using h4
  · have hne : ((t₂ : ℝ) - t₁) ≠ 0 := by
      intro h
      apply ht
      have : (t₂ : ℝ) = t₁ := by linarith
      exact_mod_cast this.symm
    refine ⟨-t₁ / (t₂ - t₁), fun i => ?_⟩
    push_cast
    field_simp
    ring

/-- The line lemma: if `v ≡ s (y - x)` modulo `p` with `s ≠ 0`, then `x + t v` is in `y + pℤ^d`
for some `t` strictly between `0` and `p`. -/
theorem time {d p : ℕ} [Fact p.Prime] (x y v : Fin d → ℤ) (s : ZMod p) (hs : s ≠ 0)
    (hv : ∀ i, (v i : ZMod p) = s * ((y i : ZMod p) - x i)) :
    ∃ t : ℕ, 0 < t ∧ t < p ∧ ∀ i, (p : ℤ) ∣ x i + t * v i - y i := by
  refine ⟨(s⁻¹).val, ?_, ZMod.val_lt _, fun i => ?_⟩
  · rw [Nat.pos_iff_ne_zero, Ne, ZMod.val_eq_zero]
    exact inv_ne_zero hs
  · rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
    push_cast
    rw [ZMod.natCast_zmod_val, hv i]
    field_simp
    ring

end Alon
