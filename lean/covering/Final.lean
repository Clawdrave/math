import NearAll

open Finset

namespace Alon

/-- Reflect the coordinates marked by `σ`. -/
def refl {d : ℕ} (n : ℕ) (σ : Fin d → Bool) (x : Fin d → ℤ) : Fin d → ℤ :=
  fun i => if σ i then n + 1 - x i else x i

theorem refl_refl {d : ℕ} (n : ℕ) (σ : Fin d → Bool) (x : Fin d → ℤ) :
    refl n σ (refl n σ x) = x := by
  funext i; simp only [refl]; split_ifs <;> ring

theorem refl_mem {d n : ℕ} (σ : Fin d → Bool) {x : Fin d → ℤ} (hx : x ∈ cube d n) :
    refl n σ x ∈ cube d n := by
  rw [mem_cube] at hx ⊢
  intro i
  have := hx i
  simp only [refl]; split_ifs <;> omega

theorem covered_refl {d n : ℕ} (σ : Fin d → Bool) {S : Finset (Fin d → ℤ)} {x : Fin d → ℤ}
    (h : Covered S x) : Covered (S.image (refl n σ)) (refl n σ x) := by
  rcases h with h | ⟨a, ha, b, hb, hab, r, hr⟩
  · exact Or.inl (mem_image_of_mem _ h)
  · refine Or.inr ⟨_, mem_image_of_mem _ ha, _, mem_image_of_mem _ hb, ?_, r, fun i => ?_⟩
    · intro h
      apply hab
      rw [← refl_refl n σ a, h, refl_refl]
    · have := hr i
      simp only [refl]
      split_ifs
      · push_cast; rw [this]; ring
      · exact this

/-- **The theorem.** In every dimension `d ≥ 2`, the cube `{1, …, n}^d` can be covered by the lines
through at most `C n^(d(d-1)/(2d-1))` of its points, where `C` depends only on `d`. -/
theorem upper_bound (d : ℕ) (hd : 2 ≤ d) : ∃ C : ℝ, ∀ n : ℕ, 1 ≤ n →
    (t n d : ℝ) ≤ C * (n : ℝ) ^ ((d : ℝ) * (d - 1) / (2 * d - 1)) := by
  classical
  have hdR : (2 : ℝ) ≤ d := by exact_mod_cast hd
  obtain ⟨C1, hC1, h1⟩ := deep_all hd
  obtain ⟨C2, hC2, n0, h2⟩ := near_all hd
  set α : ℝ := (d : ℝ) * (d - 1) / (2 * d - 1) with hα
  have hα0 : 0 ≤ α := div_nonneg (mul_nonneg (by linarith) (by linarith)) (by linarith)
  set m : ℕ := n0 + 2 ^ (16 * d) with hm
  refine ⟨2 ^ d * (C1 + d * C2) + (m : ℝ) ^ d, fun n hn => ?_⟩
  have hnR : (1 : ℝ) ≤ n := by exact_mod_cast hn
  have hn0 : (0 : ℝ) < n := by linarith
  have hnα : 1 ≤ (n : ℝ) ^ α := Real.one_le_rpow hnR hα0
  by_cases hnm : n < m
  · have a1 : (t n d : ℝ) ≤ (n : ℝ) ^ d := by exact_mod_cast t_le_pow n d
    have a2 : (n : ℝ) ^ d ≤ (m : ℝ) ^ d := by
      have : (n : ℝ) ≤ m := by exact_mod_cast hnm.le
      gcongr
    have a3 : (0 : ℝ) ≤ 2 ^ d * (C1 + d * C2) := by positivity
    have a4 : (0 : ℝ) ≤ (m : ℝ) ^ d := by positivity
    nlinarith
  push Not at hnm
  set τ : ℝ := (n : ℝ) ^ (1 - 1 / (4 * (d : ℝ))) with hτ
  have hτ0 : 0 < τ := by positivity
  have hτp : τ ^ (4 * d) = (n : ℝ) ^ (4 * d - 1) := by
    rw [hτ, ← Real.rpow_natCast, ← Real.rpow_mul hn0.le, ← Real.rpow_natCast]
    congr 1
    rw [Nat.cast_sub (by omega)]
    push_cast
    field_simp
  obtain ⟨D, hD, hDc, hDn⟩ := h1 n ((Nat.le_add_left _ _).trans hnm) τ hτ0 hτp
  choose E hE hEc hEn using h2 n ((Nat.le_add_right _ _).trans hnm)
  let S0 : Finset (Fin d → ℤ) := D ∪ univ.biUnion E
  let S : Finset (Fin d → ℤ) := (univ : Finset (Fin d → Bool)).biUnion fun σ => S0.image (refl n σ)
  have hS0 : S0 ⊆ cube d n := by
    intro y hy
    rcases mem_union.mp hy with h | h
    · exact hD h
    · obtain ⟨i, -, hi⟩ := mem_biUnion.mp h
      exact hE i hi
  have hdom : Dominates d n S := by
    refine ⟨fun y hy => ?_, fun x hx => ?_⟩
    · obtain ⟨σ, -, h⟩ := mem_biUnion.mp hy
      obtain ⟨z, hz, rfl⟩ := mem_image.mp h
      exact refl_mem σ (hS0 hz)
    · let σ : Fin d → Bool := fun i => decide ((n : ℤ) + 1 < 2 * x i)
      have hx' := refl_mem σ hx
      have hhalf : ∀ i, 2 * refl n σ x i ≤ n + 1 := by
        intro i
        simp only [refl, σ, decide_eq_true_eq]
        split_ifs <;> omega
      have hc : Covered S0 (refl n σ x) := by
        by_cases hall : ∀ i, τ ≤ (refl n σ x i : ℝ)
        · exact (hDc _ hx' hhalf hall).mono subset_union_left
        · push Not at hall
          obtain ⟨i, hi⟩ := hall
          exact (hEc i _ hx' hhalf hi.le).mono
            ((subset_biUnion_of_mem E (mem_univ i)).trans subset_union_right)
      have h := covered_refl (n := n) σ hc
      rw [refl_refl] at h
      exact h.mono (subset_biUnion_of_mem (fun σ => S0.image (refl n σ)) (mem_univ σ))
  have b1 : (S0.card : ℝ) ≤ (C1 + d * C2) * (n : ℝ) ^ α := by
    have c1 : (S0.card : ℝ) ≤ D.card + ∑ i, ((E i).card : ℝ) := by
      exact_mod_cast (card_union_le _ _).trans (Nat.add_le_add_left card_biUnion_le _)
    have c2 : ∑ i, ((E i).card : ℝ) ≤ d * (C2 * (n : ℝ) ^ α) := by
      refine (sum_le_sum fun i _ => hEn i).trans ?_
      simp
    nlinarith
  have b2 : (S.card : ℝ) ≤ 2 ^ d * S0.card := by
    have : S.card ≤ 2 ^ d * S0.card := by
      refine (card_biUnion_le_card_mul _ _ _ fun σ _ => card_image_le).trans ?_
      simp
    exact_mod_cast this
  have b3 : (t n d : ℝ) ≤ S.card := by exact_mod_cast t_le hdom
  have b4 : (0 : ℝ) ≤ (m : ℝ) ^ d * (n : ℝ) ^ α := by positivity
  calc (t n d : ℝ) ≤ 2 ^ d * S0.card := b3.trans b2
    _ ≤ 2 ^ d * ((C1 + d * C2) * (n : ℝ) ^ α) := by gcongr
    _ ≤ _ := by linarith

end Alon

#print axioms Alon.upper_bound
