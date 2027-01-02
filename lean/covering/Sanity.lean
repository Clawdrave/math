import Final
import Mathlib.LinearAlgebra.AffineSpace.AffineSubspace.Basic
import Mathlib.Analysis.Normed.Module.Basic

open Finset

namespace Alon

/-- `OnLine` is the usual notion: `x` is on the affine line through `a` and `b` in `ℝ^d`. -/
theorem onLine_iff {d : ℕ} (a b x : Fin d → ℤ) :
    OnLine a b x ↔ (fun i => (x i : ℝ)) ∈
      (AffineSubspace.mk' (fun i => (a i : ℝ)) (Submodule.span ℝ {fun i => (b i : ℝ) - a i})) := by
  rw [AffineSubspace.mem_mk', Submodule.mem_span_singleton]
  constructor
  · rintro ⟨r, h⟩
    refine ⟨r, funext fun i => ?_⟩
    simp only [Pi.smul_apply, smul_eq_mul, vsub_eq_sub, Pi.sub_apply, h i]; ring
  · rintro ⟨r, h⟩
    refine ⟨r, fun i => ?_⟩
    have := congrFun h i
    simp only [Pi.smul_apply, smul_eq_mul, vsub_eq_sub, Pi.sub_apply] at this
    linarith

/-- The minimum is attained by a real set of points. -/
theorem t_spec (n d : ℕ) : ∃ S, Dominates d n S ∧ S.card = t n d :=
  Nat.sInf_mem (s := {k | ∃ S, Dominates d n S ∧ S.card = k})
    ⟨(cube d n).card, cube d n, ⟨Subset.refl _, fun _ hq => Or.inl hq⟩, rfl⟩

/-- The corners `(1,1)` and `(2,2)` don't cover `(1,2)`: being covered is a real condition. -/
example : ¬ Covered ({![1, 1], ![2, 2]} : Finset (Fin 2 → ℤ)) ![1, 2] := by
  rintro (h | ⟨a, ha, b, hb, hab, r, h⟩)
  · revert h; decide
  · have h0 := h 0; have h1 := h 1
    simp only [mem_insert, mem_singleton] at ha hb
    rcases ha with rfl | rfl <;> rcases hb with rfl | rfl
    · exact hab rfl
    · norm_num at h0 h1; rw [h0] at h1; norm_num at h1
    · norm_num at h0 h1; rw [h1] at h0; norm_num at h0
    · exact hab rfl

/-- The exponents the theorem gives in dimensions 2, 3 and 4. -/
example : ((2 : ℝ) * (2 - 1) / (2 * 2 - 1) = 2 / 3) ∧ ((3 : ℝ) * (3 - 1) / (2 * 3 - 1) = 6 / 5) ∧
    ((4 : ℝ) * (4 - 1) / (2 * 4 - 1) = 12 / 7) := by norm_num

end Alon
