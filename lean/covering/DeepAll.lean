import Deep
import Mathlib.NumberTheory.Bertrand
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Pow.NNReal
import Mathlib.Algebra.BigOperators.Ring.Finset

open Finset

namespace Alon

/-- Bertrand's postulate for real numbers. -/
theorem prime_near (P : ℝ) (hP : 2 ≤ P) : ∃ p : ℕ, p.Prime ∧ P / 2 < p ∧ (p : ℝ) ≤ P := by
  have h0 : ⌊P / 2⌋₊ ≠ 0 := by
    have : 1 ≤ ⌊P / 2⌋₊ := Nat.le_floor (by push_cast; linarith)
    omega
  obtain ⟨p, hp, h1, h2⟩ := Nat.exists_prime_lt_and_le_two_mul _ h0
  refine ⟨p, hp, ?_, ?_⟩
  · have := Nat.lt_floor_add_one (P / 2)
    have h3 : (⌊P / 2⌋₊ : ℝ) + 1 ≤ p := by exact_mod_cast h1
    linarith
  · have h3 : (p : ℝ) ≤ 2 * ⌊P / 2⌋₊ := by exact_mod_cast h2
    have := Nat.floor_le (by linarith : (0 : ℝ) ≤ P / 2)
    linarith

/-- The right prime for one box whose sides are between `τ / 2` and `n`, where `τ^(4d) = n^(4d-1)`. -/
theorem box_prime {d n : ℕ} (hd : 2 ≤ d) (hn : 2 ^ (16 * d) ≤ n) (τ : ℝ) (hτ0 : 0 < τ)
    (hτ : τ ^ (4 * d) = (n : ℝ) ^ (4 * d - 1)) (A : Fin d → ℕ) (hA1 : ∀ i, τ / 2 ≤ A i)
    (hA2 : ∀ i, A i ≤ n) :
    ∃ p : ℕ, p.Prime ∧ (∀ i, A i ≤ p * p) ∧ (2 * (p * p)) ^ d < p * ∏ i, A i ∧
      ((∏ i, (3 * A i / p) : ℕ) : ℝ) ≤
        6 ^ d * 2 ^ (d + 1) * ∏ i, (A i : ℝ) ^ (((d : ℝ) - 1) / (2 * d - 1)) := by
  have hdR : (2 : ℝ) ≤ d := by exact_mod_cast hd
  have hn1 : (1 : ℝ) ≤ n := by
    have : 1 ≤ n := le_trans Nat.one_le_two_pow hn
    exact_mod_cast this
  have hApos : ∀ i, (0 : ℝ) < A i := fun i => lt_of_lt_of_le (by positivity) (hA1 i)
  set W : ℝ := ∏ i, (A i : ℝ) with hW
  have hWpos : 0 < W := prod_pos fun i _ => hApos i
  have hW1 : (τ / 2) ^ d ≤ W := by
    have h := prod_le_prod₀ (s := (univ : Finset (Fin d))) (f := fun _ => τ / 2)
      (g := fun i => (A i : ℝ)) (fun i _ => by positivity) fun i _ => hA1 i
    rw [prod_const, card_univ, Fintype.card_fin] at h
    exact h
  set P : ℝ := (W / 2 ^ (d + 1)) ^ (1 / (2 * (d : ℝ) - 1)) with hP
  have hPpos : 0 < P := by positivity
  have hPpow : P ^ (2 * d - 1) = W / 2 ^ (d + 1) := by
    rw [hP, ← Real.rpow_natCast, ← Real.rpow_mul (by positivity)]
    have : ((2 * d - 1 : ℕ) : ℝ) = 2 * d - 1 := by
      rw [Nat.cast_sub (by omega)]; push_cast; ring
    rw [this, one_div_mul_cancel (by linarith), Real.rpow_one]
  have hP2 : 4 * (n : ℝ) ≤ P ^ 2 := by
    have h1 : (4 * (n : ℝ)) ^ (2 * (2 * d - 1)) ≤ (P ^ 2) ^ (2 * (2 * d - 1)) := by
      have e1 : (P ^ 2) ^ (2 * (2 * d - 1)) = (W / 2 ^ (d + 1)) ^ 4 := by
        rw [← hPpow]; ring
      have e2 : ((τ / 2) ^ d / 2 ^ (d + 1)) ^ 4 = (n : ℝ) ^ (4 * d - 1) / 2 ^ (8 * d + 4) := by
        rw [← hτ, div_pow, div_pow, div_pow, ← pow_mul, ← pow_mul, ← pow_mul, div_div, ← pow_add,
          show d * 4 = 4 * d by ring, show 4 * d + (d + 1) * 4 = 8 * d + 4 by ring]
      have h2 : ((τ / 2) ^ d / 2 ^ (d + 1)) ^ 4 ≤ (W / 2 ^ (d + 1)) ^ 4 := by gcongr
      rw [e1]
      refine le_trans ?_ h2
      rw [e2, le_div_iff₀ (by positivity)]
      have hnR : (2 : ℝ) ^ (16 * d) ≤ n := by exact_mod_cast hn
      obtain ⟨k, rfl⟩ : ∃ k, d = k + 1 := ⟨d - 1, by omega⟩
      have e3 : 4 * (k + 1) - 1 = 2 * (2 * (k + 1) - 1) + 1 := by omega
      have e4 : 2 * (2 * (k + 1) - 1) = 4 * k + 2 := by omega
      rw [e3, e4, mul_pow, pow_succ (n : ℝ) (4 * k + 2)]
      have e5 : (4 : ℝ) ^ (4 * k + 2) * (n : ℝ) ^ (4 * k + 2) * 2 ^ (8 * (k + 1) + 4)
          = (n : ℝ) ^ (4 * k + 2) * 2 ^ (16 * (k + 1)) := by
        rw [show (4 : ℝ) = 2 ^ 2 by norm_num, ← pow_mul]; ring
      rw [e5]
      gcongr
    exact le_of_pow_le_pow_left₀ (by omega) (by positivity) h1
  have hPge : 2 ≤ P := by nlinarith
  obtain ⟨p, hp, hp1, hp2⟩ := prime_near P hPge
  have hp0 : (0 : ℝ) < p := by exact_mod_cast hp.pos
  refine ⟨p, hp, fun i => ?_, ?_, ?_⟩
  · have h1 : (n : ℝ) ≤ p * p := by nlinarith
    exact (hA2 i).trans (by exact_mod_cast h1)
  · have h1 : ((2 * ((p : ℝ) * p)) ^ d) < p * W := by
      have e : (2 * ((p : ℝ) * p)) ^ d = 2 ^ d * p * (p : ℝ) ^ (2 * d - 1) := by
        obtain ⟨k, rfl⟩ : ∃ k, d = k + 1 := ⟨d - 1, by omega⟩
        rw [show 2 * (k + 1) - 1 = 2 * k + 1 by omega]; ring
      have h2 : (p : ℝ) ^ (2 * d - 1) ≤ W / 2 ^ (d + 1) := by rw [← hPpow]; gcongr
      calc _ = 2 ^ d * p * (p : ℝ) ^ (2 * d - 1) := e
        _ ≤ 2 ^ d * p * (W / 2 ^ (d + 1)) := by gcongr
        _ = p * W / 2 := by field_simp; ring
        _ < p * W := by have : 0 < p * W := by positivity
                        linarith
    have h2 : (((2 * (p * p)) ^ d : ℕ) : ℝ) < ((p * ∏ i, A i : ℕ) : ℝ) := by push_cast; exact h1
    exact_mod_cast h2
  · have h1 : ((∏ i, (3 * A i / p) : ℕ) : ℝ) ≤ ∏ i, (6 * (A i : ℝ) / P) := by
      push_cast
      refine prod_le_prod₀ (fun i _ => by positivity) fun i _ => ?_
      refine (Nat.cast_div_le (α := ℝ)).trans ?_
      rw [div_le_div_iff₀ hp0 hPpos]
      push_cast
      have := (hApos i).le
      nlinarith
    refine h1.trans ?_
    have e1 : ∏ i, (6 * (A i : ℝ) / P) = 6 ^ d * (W / P ^ d) := by
      rw [prod_div_distrib, prod_mul_distrib]; simp [hW]; ring
    have e2 : ∏ i, (A i : ℝ) ^ (((d : ℝ) - 1) / (2 * d - 1)) = W ^ (((d : ℝ) - 1) / (2 * d - 1)) :=
      Real.finsetProd_rpow _ _ (fun i _ => (hApos i).le) _
    rw [e1, e2, mul_assoc]
    refine mul_le_mul_of_nonneg_left ?_ (by positivity)
    rw [div_le_iff₀ (by positivity)]
    have e3 : P ^ d = (W / 2 ^ (d + 1)) ^ ((d : ℝ) / (2 * d - 1)) := by
      rw [hP, ← Real.rpow_natCast, ← Real.rpow_mul (by positivity)]; congr 1; ring
    have h2 : ((2 : ℝ) ^ (d + 1)) ^ ((d : ℝ) / (2 * d - 1)) ≤ 2 ^ (d + 1) := by
      have : ((2 : ℝ) ^ (d + 1)) ^ ((d : ℝ) / (2 * d - 1)) ≤ ((2 : ℝ) ^ (d + 1)) ^ (1 : ℝ) := by
        apply Real.rpow_le_rpow_of_exponent_le (one_le_pow₀ (by norm_num))
        rw [div_le_one (by linarith)]; linarith
      simpa using this
    have h3 : (0 : ℝ) < ((2 : ℝ) ^ (d + 1)) ^ ((d : ℝ) / (2 * d - 1)) := by positivity
    have e4 : W = W ^ (((d : ℝ) - 1) / (2 * d - 1)) * W ^ ((d : ℝ) / (2 * d - 1)) := by
      rw [← Real.rpow_add hWpos, ← add_div]
      have : ((d : ℝ) - 1 + d) / (2 * d - 1) = 1 := by
        rw [div_eq_one_iff_eq (by linarith)]; ring
      rw [this, Real.rpow_one]
    rw [e3, Real.div_rpow hWpos.le (by positivity)]
    calc W = W ^ (((d : ℝ) - 1) / (2 * d - 1)) * W ^ ((d : ℝ) / (2 * d - 1)) * 1 := by
          rw [mul_one]; exact e4
      _ ≤ W ^ (((d : ℝ) - 1) / (2 * d - 1)) * W ^ ((d : ℝ) / (2 * d - 1)) *
          (2 ^ (d + 1) / ((2 : ℝ) ^ (d + 1)) ^ ((d : ℝ) / (2 * d - 1))) := by
          refine mul_le_mul_of_nonneg_left ?_ (by positivity)
          rwa [le_div_iff₀ h3, one_mul]
      _ = _ := by ring

/-- The far-from-walls half, for every large `n`. -/
theorem deep_all {d : ℕ} (hd : 2 ≤ d) : ∃ C : ℝ, 0 ≤ C ∧ ∀ n : ℕ, 2 ^ (16 * d) ≤ n →
    ∀ τ : ℝ, 0 < τ → τ ^ (4 * d) = (n : ℝ) ^ (4 * d - 1) →
    ∃ S ⊆ cube d n, (∀ x ∈ cube d n, (∀ i, 2 * x i ≤ n + 1) → (∀ i, τ ≤ x i) → Covered S x) ∧
      (S.card : ℝ) ≤ C * (n : ℝ) ^ ((d : ℝ) * (d - 1) / (2 * d - 1)) := by
  classical
  have hdR : (2 : ℝ) ≤ d := by exact_mod_cast hd
  set β : ℝ := ((d : ℝ) - 1) / (2 * d - 1) with hβ
  have hβ0 : 0 < β := div_pos (by linarith) (by linarith)
  set g : ℝ := (2 : ℝ) ^ β with hg
  have hg1 : 1 < g := Real.one_lt_rpow (by norm_num) hβ0
  refine ⟨6 ^ d * 2 ^ (d + 1) * (g / (g - 1)) ^ d, ?_, ?_⟩
  · have : 0 < g - 1 := by linarith
    positivity
  intro n hn τ hτ0 hτ
  have hn0 : 0 < n := lt_of_lt_of_le (by positivity) hn
  have hnR : (0 : ℝ) < n := by exact_mod_cast hn0
  have hex : ∀ A : Fin d → ℕ, ∃ p : ℕ, ((∀ i, τ / 2 ≤ A i) ∧ (∀ i, A i ≤ n)) →
      p.Prime ∧ (∀ i, A i ≤ p * p) ∧ (2 * (p * p)) ^ d < p * ∏ i, A i ∧
      ((∏ i, (3 * A i / p) : ℕ) : ℝ) ≤ 6 ^ d * 2 ^ (d + 1) * ∏ i, (A i : ℝ) ^ β := by
    intro A
    by_cases h : (∀ i, τ / 2 ≤ A i) ∧ (∀ i, A i ≤ n)
    · obtain ⟨p, hp⟩ := box_prime hd hn τ hτ0 hτ A h.1 h.2
      exact ⟨p, fun _ => hp⟩
    · exact ⟨0, fun h' => absurd h' h⟩
  choose q hq using hex
  let J : Finset (Fin d → ℕ) := Fintype.piFinset fun _ => range (Nat.log 2 n + 1)
  let pw : (Fin d → ℕ) → (Fin d → ℕ) := fun j i => 2 ^ j i
  let J' := J.filter fun j => (∀ i, τ / 2 ≤ (pw j i : ℝ)) ∧ ∀ i, pw j i ≤ n
  refine ⟨J'.biUnion fun j => box d n (q (pw j)) (pw j), ?_, ?_, ?_⟩
  · intro y hy
    simp only [mem_biUnion] at hy
    obtain ⟨j, -, hj⟩ := hy
    exact (mem_filter.mp hj).1
  · intro x hx h2 hτx
    rw [mem_cube] at hx
    let j : Fin d → ℕ := fun i => Nat.log 2 (x i).toNat
    have hx0 : ∀ i, (x i).toNat ≠ 0 := fun i => by have := (hx i).1; omega
    have l1 : ∀ i, 2 ^ j i ≤ (x i).toNat := fun i => Nat.pow_log_le_self 2 (hx0 i)
    have l2 : ∀ i, (x i).toNat < 2 ^ (j i + 1) := fun i => Nat.lt_pow_succ_log_self (by norm_num) _
    have l1' : ∀ i, ((pw j i : ℕ) : ℤ) ≤ x i := fun i => by
      have := l1 i; have := (hx i).1; simp only [pw]; omega
    have l2' : ∀ i, x i < 2 * ((pw j i : ℕ) : ℤ) := fun i => by
      have h := l2 i; rw [pow_succ] at h; have := (hx i).1; simp only [pw]; omega
    have hgood : (∀ i, τ / 2 ≤ (pw j i : ℝ)) ∧ ∀ i, pw j i ≤ n := by
      refine ⟨fun i => ?_, fun i => ?_⟩
      · have h3 : (x i : ℝ) < 2 * (pw j i : ℝ) := by exact_mod_cast l2' i
        have := hτx i
        linarith
      · have h3 := (l1' i).trans (hx i).2
        exact_mod_cast h3
    have hmem : j ∈ J' := by
      simp only [J', J, mem_filter, Fintype.mem_piFinset, mem_range]
      refine ⟨fun i => Nat.lt_succ_of_le (Nat.log_mono_right ?_), hgood⟩
      have := (hx i).2; omega
    obtain ⟨hp, hA, hW, -⟩ := hq (pw j) hgood
    have : Fact (q (pw j)).Prime := ⟨hp⟩
    refine Covered.mono ?_ (box_covers (n := n) (p := q (pw j)) (pw j)
      (fun i => by simp only [pw]; positivity) hA hW x l1' l2' h2)
    exact subset_biUnion_of_mem (fun j => box d n (q (pw j)) (pw j)) hmem
  · have h1 : ((J'.biUnion fun j => box d n (q (pw j)) (pw j)).card : ℝ) ≤
        ∑ j ∈ J', 6 ^ d * 2 ^ (d + 1) * ∏ i, (pw j i : ℝ) ^ β := by
      have h2 : ((J'.biUnion fun j => box d n (q (pw j)) (pw j)).card : ℝ) ≤
          ∑ j ∈ J', ((box d n (q (pw j)) (pw j)).card : ℝ) := by exact_mod_cast card_biUnion_le
      refine h2.trans (sum_le_sum fun j hj => ?_)
      obtain ⟨hp, -, -, hc⟩ := hq (pw j) (mem_filter.mp hj).2
      refine le_trans ?_ hc
      exact_mod_cast card_box_le d n _ (pw j) hp.pos
    refine h1.trans ?_
    have h3 : ∑ j ∈ J', 6 ^ d * 2 ^ (d + 1) * ∏ i, (pw j i : ℝ) ^ β ≤
        ∑ j ∈ J, 6 ^ d * 2 ^ (d + 1) * ∏ i, (pw j i : ℝ) ^ β :=
      sum_le_sum_of_subset_of_nonneg (filter_subset _ _) fun j _ _ => by positivity
    refine h3.trans ?_
    rw [← mul_sum, mul_assoc (6 ^ d * 2 ^ (d + 1) : ℝ)]
    refine mul_le_mul_of_nonneg_left ?_ (by positivity)
    have e1 : ∀ k : ℕ, ((2 ^ k : ℕ) : ℝ) ^ β = g ^ k := fun k => by
      push_cast
      rw [hg, ← Real.rpow_natCast, ← Real.rpow_mul (by norm_num), ← Real.rpow_natCast,
        ← Real.rpow_mul (by norm_num), mul_comm]
    have e2 : ∑ j ∈ J, ∏ i, (pw j i : ℝ) ^ β = (∑ k ∈ range (Nat.log 2 n + 1), g ^ k) ^ d := by
      simp only [pw, e1]
      rw [sum_prod_piFinset (range (Nat.log 2 n + 1)) fun (_ : Fin d) k => g ^ k]
      simp
    rw [e2]
    have h4 : ∑ k ∈ range (Nat.log 2 n + 1), g ^ k ≤ g / (g - 1) * (n : ℝ) ^ β := by
      rw [geom_sum_eq hg1.ne']
      have h5 : g ^ Nat.log 2 n ≤ (n : ℝ) ^ β := by
        rw [← e1]
        refine Real.rpow_le_rpow (by positivity) ?_ hβ0.le
        exact_mod_cast Nat.pow_log_le_self 2 hn0.ne'
      rw [div_mul_eq_mul_div]
      refine div_le_div_of_nonneg_right ?_ (by linarith)
      rw [pow_succ]
      nlinarith
    have h6 : (0 : ℝ) ≤ ∑ k ∈ range (Nat.log 2 n + 1), g ^ k :=
      sum_nonneg fun k _ => by positivity
    calc _ ≤ (g / (g - 1) * (n : ℝ) ^ β) ^ d := by gcongr
      _ = (g / (g - 1)) ^ d * ((n : ℝ) ^ β) ^ d := by rw [mul_pow]
      _ = _ := by
          rw [← Real.rpow_natCast ((n : ℝ) ^ β), ← Real.rpow_mul hnR.le]
          congr 2
          rw [hβ]; ring

end Alon
