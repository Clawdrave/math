import Near
import DeepAll

open Finset

namespace Alon

/-- Positive powers of `n` pass any bound. -/
theorem pow_large (c B : ℝ) (hc : 0 < c) : ∃ n0 : ℕ, ∀ n : ℕ, n0 ≤ n → B ≤ (n : ℝ) ^ c := by
  have h := ((tendsto_rpow_atTop hc).comp tendsto_natCast_atTop_atTop).eventually_ge_atTop B
  exact Filter.eventually_atTop.mp h

theorem alg {d : ℕ} (a P : ℝ) (hP : 0 < P) (hd : 2 ≤ d) :
    a / 32 ^ d * P ^ d = a * P ^ (2 * d - 1) / (32 * P) ^ d * P := by
  have b1 : P ^ (2 * d - 1) * P = P ^ d * P ^ d := by
    rw [← pow_succ, ← pow_add]; congr 1; omega
  have b2 : a * P ^ (2 * d - 1) / (32 * P) ^ d * P = a * (P ^ (2 * d - 1) * P) / (32 * P) ^ d := by
    ring
  rw [b2, b1, mul_pow, div_mul_eq_mul_div, div_eq_div_iff (by positivity) (by positivity)]
  ring

set_option maxHeartbeats 1600000 in
/-- The near-a-wall half, for every large `n` and every coordinate `i0`. -/
theorem near_all {d : ℕ} (hd : 2 ≤ d) : ∃ C : ℝ, 0 ≤ C ∧ ∃ n0 : ℕ, ∀ n : ℕ, n0 ≤ n →
    ∀ i0 : Fin d, ∃ S ⊆ cube d n,
      (∀ x ∈ cube d n, (∀ i, 2 * x i ≤ n + 1) → (x i0 : ℝ) ≤ (n : ℝ) ^ (1 - 1 / (4 * (d : ℝ))) →
        Covered S x) ∧
      (S.card : ℝ) ≤ C * (n : ℝ) ^ ((d : ℝ) * (d - 1) / (2 * d - 1)) := by
  have hdR : (2 : ℝ) ≤ d := by exact_mod_cast hd
  have hd0 : (0 : ℝ) < d := by linarith
  have hD : (0 : ℝ) < 2 * d - 1 := by linarith
  set η : ℝ := 1 / (4 * (d : ℝ)) with hη
  set ε : ℝ := 1 / (16 * (d : ℝ)) with hε
  set π : ℝ := (d - η - ε) / (2 * d - 1) with hπ
  have hη0 : 0 < η := by positivity
  have hε0 : 0 < ε := by positivity
  have hdη : d * η = 1 / 4 := by rw [hη]; field_simp
  have hdε : d * ε = 1 / 16 := by rw [hε]; field_simp
  have hη8 : η ≤ 1 / 8 := by nlinarith
  have hε32 : ε ≤ 1 / 32 := by nlinarith
  have hπD : π * (2 * d - 1) = d - η - ε := by
    rw [hπ]; exact div_mul_cancel₀ _ hD.ne'
  have hπ1 : 1 ≤ 2 * π := by nlinarith
  have hπ2 : π ≤ 2 / 3 := by
    rw [hπ, div_le_iff₀ hD]; nlinarith
  have hπ0 : 0 < π := by linarith
  have hgap : 0 < 1 - η - π := by linarith
  obtain ⟨n1, h1⟩ := pow_large η 2 hη0
  obtain ⟨n2, h2⟩ := pow_large (ε / 2) (2 * 32 ^ d) (by linarith)
  obtain ⟨n3, h3⟩ := pow_large (1 - η - π) 32 hgap
  obtain ⟨n4, h4⟩ := pow_large π 2 hπ0
  refine ⟨((32 * d ^ 2 + 1 : ℕ) : ℝ) * 5 ^ d, by positivity, n1 + n2 + n3 + n4 + 2, ?_⟩
  intro n hn i0
  have h1 := h1 n (by omega)
  have h2 := h2 n (by omega)
  have h3 := h3 n (by omega)
  have h4 := h4 n (by omega)
  have hn2 : 2 ≤ n := by omega
  have hnR : (2 : ℝ) ≤ n := by exact_mod_cast hn2
  have hn0 : (0 : ℝ) < n := by linarith
  have hn1 : (1 : ℝ) ≤ n := by linarith
  set N : ℝ := (n : ℝ) ^ π with hN
  have hN0 : 0 < N := by positivity
  obtain ⟨p, hp, hp1, hp2⟩ := prime_near N h4
  have : Fact p.Prime := ⟨hp⟩
  have hp0 : (0 : ℝ) < p := by exact_mod_cast hp.pos
  have hpn : n < 4 * (p * p) := by
    have e1 : (n : ℝ) ≤ N * N := by
      rw [hN, ← Real.rpow_add hn0]
      calc (n : ℝ) = (n : ℝ) ^ (1 : ℝ) := (Real.rpow_one _).symm
        _ ≤ _ := Real.rpow_le_rpow_of_exponent_le hn1 (by linarith)
    have e2 : (n : ℝ) < 4 * ((p : ℝ) * p) := by nlinarith
    exact_mod_cast e2
  set T : ℕ := ⌊(n : ℝ) ^ (1 - η)⌋₊ with hT
  have hTle : (T : ℝ) ≤ (n : ℝ) ^ (1 - η) := Nat.floor_le (by positivity)
  have hTge : (n : ℝ) ^ (1 - η) < T + 1 := Nat.lt_floor_add_one _
  have hsplit : (n : ℝ) ^ (1 - η) * (n : ℝ) ^ η = n := by
    rw [← Real.rpow_add hn0]; simp
  have hbig : 32 * N ≤ (n : ℝ) ^ (1 - η) := by
    have e : (n : ℝ) ^ (1 - η) = (n : ℝ) ^ (1 - η - π) * N := by
      rw [hN, ← Real.rpow_add hn0]; congr 1; ring
    rw [e]; exact mul_le_mul_of_nonneg_right h3 hN0.le
  have h2T : 2 * T ≤ n := by
    have e0 : (0 : ℝ) < (n : ℝ) ^ (1 - η) := by positivity
    have e1 : (2 : ℝ) * T ≤ n := by nlinarith
    exact_mod_cast e1
  let e : Fin d → ℝ := fun i => 1 - if i = i0 then η else 0
  have he0 : e i0 = 1 - η := by simp [e]
  have he1 : ∀ i, i ≠ i0 → e i = 1 := fun i hi => by simp [e, hi]
  have hesum : ∑ i, e i = d - η := by simp [e]
  have hege : ∀ i, 1 - η ≤ e i := fun i => by
    by_cases hi : i = i0
    · rw [hi, he0]
    · rw [he1 i hi]; linarith
  let X : Fin d → ℕ := fun i => if i = i0 then T else (n + 1) / 2
  let Y : Fin d → ℕ := fun i => if i = i0 then T else n / 2
  let U : Fin d → ℕ := fun i => Y i / (4 * p)
  let M : Fin d → ℕ := fun i => X i + Y i
  have hMn : ∀ i, M i ≤ n := fun i => by
    simp only [M, X, Y]; split_ifs <;> omega
  have hYn : ∀ i, 2 * Y i ≤ n := fun i => by
    simp only [Y]; split_ifs <;> omega
  have hM2 : ∀ i, (M i : ℝ) ≤ 2 * (n : ℝ) ^ e i := fun i => by
    by_cases hi : i = i0
    · simp only [M, X, Y, hi, if_true, he0]; push_cast; linarith
    · have := hMn i
      have h' : (M i : ℝ) ≤ n := by exact_mod_cast this
      rw [he1 i hi, Real.rpow_one]; linarith
  have hY4 : ∀ i, (n : ℝ) ^ e i / 4 ≤ Y i := fun i => by
    by_cases hi : i = i0
    · simp only [Y, hi, if_true, he0]; linarith
    · simp only [Y, hi, if_false]
      rw [he1 i hi, Real.rpow_one]
      have h' : n ≤ 2 * (n / 2) + 1 := by omega
      have h'' : (n : ℝ) ≤ 2 * ((n / 2 : ℕ) : ℝ) + 1 := by exact_mod_cast h'
      linarith
  have hUY : ∀ i, 4 * p * U i ≤ Y i := fun i => Nat.mul_div_le _ _
  have hU2 : ∀ i, 2 * U i < p := fun i => by
    by_contra hcon
    push Not at hcon
    have a1 := hUY i
    have a2 := hYn i
    have a3 : 4 * p * p ≤ 4 * p * (2 * U i) := Nat.mul_le_mul_left _ hcon
    nlinarith
  have hUge : ∀ i, (n : ℝ) ^ e i / (32 * p) ≤ U i := fun i => by
    have a1 : Y i < 4 * p * (U i + 1) := by
      have := Nat.lt_mul_div_succ (Y i) (by have := hp.pos; omega : 0 < 4 * p)
      simpa [U] using this
    have a2 : (Y i : ℝ) < 4 * p * (U i + 1) := by exact_mod_cast a1
    have a3 := hY4 i
    have a4 : 32 * (p : ℝ) ≤ (n : ℝ) ^ e i := by
      calc 32 * (p : ℝ) ≤ 32 * N := by linarith
        _ ≤ (n : ℝ) ^ (1 - η) := hbig
        _ ≤ _ := Real.rpow_le_rpow_of_exponent_le hn1 (hege i)
    rw [div_le_iff₀ (by positivity)]
    nlinarith
  have hUprod : (n : ℝ) ^ (d - η) / (32 * p) ^ d ≤ ∏ i, (U i : ℝ) := by
    have a1 : ∏ i, ((n : ℝ) ^ e i / (32 * p)) = (n : ℝ) ^ (d - η) / (32 * p) ^ d := by
      rw [prod_div_distrib, ← Real.rpow_sum_of_pos hn0, hesum]; simp
    rw [← a1]
    exact prod_le_prod₀ (fun i _ => by positivity) fun i _ => hUge i
  set ρ : ℕ := ⌊(n : ℝ) ^ ε / 32 ^ d⌋₊ with hρ
  have hρle : (ρ : ℝ) ≤ (n : ℝ) ^ ε / 32 ^ d := Nat.floor_le (by positivity)
  have hpD : (n : ℝ) ^ ε * (p : ℝ) ^ (2 * d - 1) ≤ (n : ℝ) ^ (d - η) := by
    have a1 : (p : ℝ) ^ (2 * d - 1) ≤ N ^ (2 * d - 1) := by gcongr
    have a2 : N ^ (2 * d - 1) = (n : ℝ) ^ (d - η - ε) := by
      rw [hN, ← Real.rpow_natCast, ← Real.rpow_mul hn0.le, Nat.cast_sub (by omega)]
      push_cast
      rw [hπD]
    calc _ ≤ (n : ℝ) ^ ε * (n : ℝ) ^ (d - η - ε) := by rw [← a2]; gcongr
      _ = _ := by rw [← Real.rpow_add hn0]; congr 1; ring
  have hρp : ρ * p ^ d ≤ (∏ i, U i) * p := by
    have a1 : (ρ : ℝ) * (p : ℝ) ^ d ≤ (∏ i, (U i : ℝ)) * p := by
      calc (ρ : ℝ) * (p : ℝ) ^ d ≤ (n : ℝ) ^ ε / 32 ^ d * (p : ℝ) ^ d := by gcongr
        _ = ((n : ℝ) ^ ε * (p : ℝ) ^ (2 * d - 1)) / (32 * p) ^ d * p := alg _ _ hp0 hd
        _ ≤ (n : ℝ) ^ (d - η) / (32 * p) ^ d * p := by gcongr
        _ ≤ _ := by gcongr
    exact_mod_cast a1
  have hK : n ^ d < ρ ^ (32 * d ^ 2 + 1) := by
    set a : ℝ := (n : ℝ) ^ (ε / 2) with ha
    have a0 : (1 : ℝ) ≤ 32 ^ d := one_le_pow₀ (by norm_num)
    have a1 : (n : ℝ) ^ ε = a * a := by rw [ha, ← Real.rpow_add hn0]; congr 1; ring
    have a2 : a ≤ ρ := by
      have b1 : (n : ℝ) ^ ε / 32 ^ d < ρ + 1 := Nat.lt_floor_add_one _
      have b2 : 2 * a ≤ (n : ℝ) ^ ε / 32 ^ d := by
        rw [le_div_iff₀ (by positivity), a1]
        have : 0 < a := by positivity
        nlinarith
      linarith
    have a3 : (n : ℝ) ^ d < a ^ (32 * d ^ 2 + 1) := by
      rw [ha, ← Real.rpow_natCast, ← Real.rpow_natCast, ← Real.rpow_mul hn0.le]
      apply Real.rpow_lt_rpow_of_exponent_lt (by linarith)
      push_cast
      nlinarith
    have a4 : (n : ℝ) ^ d < (ρ : ℝ) ^ (32 * d ^ 2 + 1) :=
      lt_of_lt_of_le a3 (by gcongr)
    exact_mod_cast a4
  obtain ⟨S, hS, hcov, hcard⟩ := near (n := n) (p := p) (by omega) U X M ρ (32 * d ^ 2 + 1) hU2
    (fun i => by have := hUY i; simp only [M]; omega) hMn hρp hK
  refine ⟨S, hS, fun x hx hx2 hx0 => hcov x hx fun i => ?_, ?_⟩
  · by_cases hi : i = i0
    · simp only [X, hi, if_true]
      have b0 := (mem_cube.mp hx i0).1
      have b1 : ((x i0).toNat : ℝ) ≤ (n : ℝ) ^ (1 - η) := by
        have : (((x i0).toNat : ℤ) : ℝ) = (x i0 : ℝ) := by
          rw [Int.toNat_of_nonneg (by omega)]
        rw [← this] at hx0
        exact_mod_cast hx0
      have b2 : (x i0).toNat ≤ T := Nat.le_floor b1
      omega
    · simp only [X, hi, if_false]
      have := hx2 i
      omega
  · have c1 : (S.card : ℝ) ≤ ((32 * d ^ 2 + 1 : ℕ) : ℝ) * ∏ i, (((M i / p : ℕ) : ℝ) + 1) := by
      exact_mod_cast hcard
    have c2 : ∏ i, (((M i / p : ℕ) : ℝ) + 1) ≤ ∏ i, (5 * (n : ℝ) ^ (e i - π)) := by
      refine prod_le_prod₀ (fun i _ => by positivity) fun i _ => ?_
      have b1 : (((M i / p : ℕ) : ℝ)) ≤ 4 * (n : ℝ) ^ (e i - π) := by
        refine (Nat.cast_div_le (α := ℝ)).trans ?_
        rw [Real.rpow_sub hn0, ← hN, ← mul_div_assoc, div_le_div_iff₀ hp0 hN0]
        have := hM2 i
        have b3 : (0 : ℝ) ≤ (n : ℝ) ^ e i := by positivity
        nlinarith
      have b2 : 1 ≤ (n : ℝ) ^ (e i - π) :=
        Real.one_le_rpow hn1 (by have := hege i; linarith)
      linarith
    have c3 : ∏ i, (5 * (n : ℝ) ^ (e i - π)) = 5 ^ d * (n : ℝ) ^ (d - η - d * π) := by
      rw [prod_mul_distrib, ← Real.rpow_sum_of_pos hn0, sum_sub_distrib, hesum]; simp
    have c4 : (n : ℝ) ^ (d - η - d * π) ≤ (n : ℝ) ^ ((d : ℝ) * (d - 1) / (2 * d - 1)) := by
      apply Real.rpow_le_rpow_of_exponent_le hn1
      rw [le_div_iff₀ hD]
      have : (d - η - d * π) * (2 * d - 1) = (d - η) * (2 * d - 1) - d * (d - η - ε) := by
        rw [← hπD]; ring
      rw [this]
      nlinarith
    calc (S.card : ℝ) ≤ _ := c1
      _ ≤ ((32 * d ^ 2 + 1 : ℕ) : ℝ) * (5 ^ d * (n : ℝ) ^ (d - η - d * π)) := by
          rw [← c3]; gcongr
      _ ≤ ((32 * d ^ 2 + 1 : ℕ) : ℝ) * (5 ^ d * (n : ℝ) ^ ((d : ℝ) * (d - 1) / (2 * d - 1))) := by
          gcongr
      _ = _ := by ring

end Alon
