import Gaps

open Finset

/-- Two full columns cover the grid. -/
theorem D_le_two_mul (n : ℕ) : D n ≤ 2 * n := by
  rcases lt_or_ge n 2 with h | h
  · have := D_le_sq n
    interval_cases n <;> omega
  have hd : Dominates n (Ico (0 : ℤ) 2 ×ˢ Ico (0 : ℤ) n) := by
    constructor
    · intro q hq
      simp only [mem_product, mem_Ico] at hq
      rw [mem_grid]; omega
    · intro q hq
      have hq' := mem_grid.1 hq
      right
      refine ⟨(0, q.2), by simp; omega, (1, q.2), by simp; omega, by simp, ?_⟩
      simp [OnLine]
  have := D_le hd
  rw [card_product] at this
  simpa using this

/-- The corollary with real-number bounds, writing `n = u ^ 3`. -/
theorem stepA (n m : ℕ) (hm : m.Prime) (u A B θ : ℝ) (hu : 0 < u) (hn : u ^ 3 = n)
    (hθ : 0 < θ) (hA : u ^ 2 ≤ A * m) (hB : B * m ≤ u ^ 2)
    (h5 : 2 * (A * u) < 5 * m) (h6 : 2 * (θ * u) + 1 ≤ B * u - 1)
    (h7 : 25 / 4 * (m : ℝ) ≤ θ * u * (B * u - 1 - θ * u))
    (h8 : (θ * u + 1 / 2) * m + 1 < n) :
    ∃ T : ℕ, T < n ∧ (T : ℝ) ≤ (θ * u + 1 / 2) * m + 1 ∧
      (D n : ℝ) ≤ (A * u + 1) ^ 2 + 4 * D T := by
  have hm0 : (0 : ℝ) < m := by exact_mod_cast hm.pos
  have hm1 : (1 : ℝ) ≤ m := by exact_mod_cast hm.one_lt.le
  have hn0 : 0 < n := by
    have : (0 : ℝ) < n := by rw [← hn]; positivity
    exact_mod_cast this
  obtain ⟨L, hLdef⟩ : ∃ L : ℕ, L = (n - 1) / m := ⟨_, rfl⟩
  have e1 : L * m + 1 ≤ n := by
    have := Nat.div_mul_le_self (n - 1) m
    rw [← hLdef] at this; omega
  have e2 : n ≤ L * m + m := by
    have := Nat.lt_div_mul_add (a := n - 1) hm.pos
    rw [← hLdef] at this; omega
  have r1 : (L : ℝ) * m + 1 ≤ n := by exact_mod_cast e1
  have r2 : (n : ℝ) ≤ L * m + m := by exact_mod_cast e2
  have hLA : (L : ℝ) ≤ A * u := by
    have h : (L : ℝ) * m ≤ A * u * m := by
      have : u * u ^ 2 ≤ u * (A * m) := mul_le_mul_of_nonneg_left hA hu.le
      nlinarith
    exact le_of_mul_le_mul_right h hm0
  have hLB : B * u - 1 ≤ L := by
    have h : (B * u - 1) * m ≤ L * m := by
      have : u * (B * m) ≤ u * u ^ 2 := mul_le_mul_of_nonneg_left hB hu.le
      nlinarith
    exact le_of_mul_le_mul_right h hm0
  obtain ⟨T, hT⟩ : ∃ T : ℕ, T = ⌈(θ * u + 1 / 2) * (m : ℝ)⌉₊ := ⟨_, rfl⟩
  have hθu : 0 < θ * u := by positivity
  have t1 : (θ * u + 1 / 2) * m ≤ T := by rw [hT]; exact Nat.le_ceil _
  have t2 : (T : ℝ) ≤ (θ * u + 1 / 2) * m + 1 := by
    rw [hT]; exact (Nat.ceil_lt_add_one (by positivity)).le
  have hTn : T < n := by
    have : (T : ℝ) < n := lt_of_le_of_lt t2 h8
    exact_mod_cast this
  have key : 25 / 4 * (m : ℝ) ^ 3 ≤ (T - m / 2) * (L * m - (T - m / 2)) := by
    obtain ⟨s, hs⟩ : ∃ s : ℝ, s = T - m / 2 := ⟨_, rfl⟩
    obtain ⟨w, hw⟩ : ∃ w : ℝ, w = θ * u := ⟨_, rfl⟩
    rw [← hs]
    rw [← hw] at h6 h7 t1 t2 hθu
    have s1 : w * m ≤ s := by rw [hs]; linarith
    have s2 : s ≤ w * m + 1 := by rw [hs]; linarith
    have a1 : 25 / 4 * (m : ℝ) ≤ w * (L - w) :=
      h7.trans (mul_le_mul_of_nonneg_left (by linarith) hθu.le)
    have a2 : 25 / 4 * (m : ℝ) ^ 3 ≤ w * m * (L * m - w * m) := by
      have := mul_le_mul_of_nonneg_right a1 (sq_nonneg (m : ℝ))
      nlinarith
    have a3 : s + w * m ≤ L * m := by
      have : (2 * w + 1) * m ≤ L * m := mul_le_mul_of_nonneg_right (by linarith) hm0.le
      nlinarith
    have a4 : 0 ≤ (s - w * m) * (L * m - s - w * m) := mul_nonneg (by linarith) (by linarith)
    nlinarith
  have h := step n m L T hm e1 e2 (by linarith) hTn.le key
  refine ⟨T, hTn, t2, ?_⟩
  have h' : (D n : ℝ) ≤ ((L : ℝ) + 1) ^ 2 + 4 * D T := by exact_mod_cast h
  have : ((L : ℝ) + 1) ^ 2 ≤ (A * u + 1) ^ 2 := by
    have hL0 : (0 : ℝ) ≤ L := Nat.cast_nonneg L
    gcongr
  linarith

theorem exists_cbrt (n : ℕ) : ∃ u : ℝ, 0 ≤ u ∧ u ^ 3 = n := by
  refine ⟨(n : ℝ) ^ (1 / 3 : ℝ), by positivity, ?_⟩
  rw [← Real.rpow_natCast, ← Real.rpow_mul (Nat.cast_nonneg n)]; norm_num

theorem sq_eq_rpow (n : ℕ) (u : ℝ) (hu : 0 ≤ u) (h : u ^ 3 = n) : u ^ 2 = (n : ℝ) ^ (2 / 3 : ℝ) := by
  rw [← h, ← Real.rpow_natCast u 3, ← Real.rpow_mul hu, ← Real.rpow_natCast u 2]; norm_num

/-- Using the bound for the corner size `T ≤ (k u) ^ 3`. -/
theorem corner (C k u : ℝ) (T : ℕ) (hC : 0 ≤ C) (hk : 0 ≤ k) (hu : 0 ≤ u)
    (ih : ∀ w : ℝ, 0 ≤ w → w ^ 3 = T → (D T : ℝ) ≤ C * w ^ 2) (hT : (T : ℝ) ≤ k ^ 3 * u ^ 3) :
    (D T : ℝ) ≤ C * k ^ 2 * u ^ 2 := by
  obtain ⟨w, hw0, hw⟩ := exists_cbrt T
  have h1 : w ≤ k * u := by
    refine le_of_pow_le_pow_left₀ (n := 3) (by norm_num) (by positivity) ?_
    rw [hw, mul_pow]; exact hT
  calc (D T : ℝ) ≤ C * w ^ 2 := ih w hw0 hw
    _ ≤ C * (k * u) ^ 2 := by gcongr
    _ = _ := by ring

/-- Unconditional: no assumption beyond Lean's standard axioms. -/
theorem aux240 : ∀ n : ℕ, ∀ u : ℝ, 0 ≤ u → u ^ 3 = n → (D n : ℝ) ≤ 240 * u ^ 2 := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro u hu0 hu
  rcases le_total u 120 with h | h
  · have h1 : (D n : ℝ) ≤ 2 * n := by exact_mod_cast D_le_two_mul n
    rw [← hu] at h1
    have : 0 ≤ u ^ 2 * (120 - u) := mul_nonneg (sq_nonneg u) (by linarith)
    nlinarith
  have hu2 : 120 * u ≤ u ^ 2 := by nlinarith
  have hu3 : 120 * u ^ 2 ≤ u ^ 3 := by nlinarith [mul_nonneg (sq_nonneg u) (sub_nonneg.2 h)]
  obtain ⟨X, hX⟩ : ∃ X : ℕ, X = ⌈u ^ 2 / 10.4⌉₊ := ⟨_, rfl⟩
  have x1 : u ^ 2 / 10.4 ≤ X := by rw [hX]; exact Nat.le_ceil _
  have x2 : (X : ℝ) < u ^ 2 / 10.4 + 1 := by rw [hX]; exact Nat.ceil_lt_add_one (by positivity)
  have hX0 : X ≠ 0 := by
    intro h0; rw [h0] at x1; norm_num at x1; nlinarith
  obtain ⟨m, hm, m1, m2⟩ := Nat.exists_prime_lt_and_le_two_mul X hX0
  have m1' : (X : ℝ) < m := by exact_mod_cast m1
  have m2' : (m : ℝ) ≤ 2 * X := by exact_mod_cast m2
  norm_num at x1 x2
  have b1 : (m : ℝ) ≤ u ^ 2 / 5.19 := by norm_num; linarith
  norm_num at b1
  have hmu : (0.245 * u + 1 / 2) * (m : ℝ) ≤ (0.245 * u + 1 / 2) * (u ^ 2 / 5.19) := by
    have : (0 : ℝ) ≤ 0.245 * u + 1 / 2 := by linarith
    apply mul_le_mul_of_nonneg_left _ this
    norm_num; linarith
  have hk : (0.245 * u + 1 / 2) * (m : ℝ) + 1 ≤ 0.3636 ^ 3 * u ^ 3 := by
    norm_num at hmu ⊢; nlinarith
  obtain ⟨T, hTn, hT, hD⟩ := stepA n m hm u 10.4 5.19 0.245 (by linarith) hu (by norm_num)
    (by norm_num; linarith) (by norm_num; linarith) (by norm_num; linarith) (by norm_num; linarith)
    (by norm_num; nlinarith) (by rw [← hu]; norm_num at hk ⊢; nlinarith)
  have hc := corner 240 0.3636 u T (by norm_num) (by norm_num) hu0 (ih T hTn) (hT.trans hk)
  norm_num at hc hD
  nlinarith

theorem dominating_240 (n : ℕ) : (D n : ℝ) ≤ 240 * (n : ℝ) ^ (2 / 3 : ℝ) := by
  obtain ⟨u, hu0, hu⟩ := exists_cbrt n
  rw [← sq_eq_rpow n u hu0 hu]; exact aux240 n u hu0 hu

theorem aux64 (hS : Schoenfeld) :
    ∀ n : ℕ, ∀ u : ℝ, 0 ≤ u → u ^ 3 = n → (D n : ℝ) ≤ 64 * u ^ 2 := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro u hu0 hu
  rcases le_total u 32 with h | h
  · have h1 : (D n : ℝ) ≤ 2 * n := by exact_mod_cast D_le_two_mul n
    rw [← hu] at h1
    have : 0 ≤ u ^ 2 * (32 - u) := mul_nonneg (sq_nonneg u) (by linarith)
    nlinarith
  rcases le_total u 63 with h' | h'
  · -- middle sizes: two columns in each corner patch
    have hu2 : 32 * u ≤ u ^ 2 := by nlinarith
    have hu3 : 32 * u ^ 2 ≤ u ^ 3 := by nlinarith [mul_nonneg (sq_nonneg u) (sub_nonneg.2 h)]
    have hu4 : u ^ 3 ≤ 63 * u ^ 2 := by nlinarith [mul_nonneg (sq_nonneg u) (sub_nonneg.2 h')]
    obtain ⟨m, hm, m1, m2⟩ := gap_mid (u ^ 2 / 5.2) (by norm_num; nlinarith) (by norm_num; nlinarith)
    norm_num at m1 m2
    have hmu : (0.31 * u + 1 / 2) * (m : ℝ) ≤ (0.31 * u + 1 / 2) * (u ^ 2 / 4.727) := by
      have : (0 : ℝ) ≤ 0.31 * u + 1 / 2 := by linarith
      apply mul_le_mul_of_nonneg_left _ this
      norm_num; linarith
    have hk : (0.31 * u + 1 / 2) * (m : ℝ) + 1 ≤ 0.069 * u ^ 3 := by
      norm_num at hmu ⊢; nlinarith
    obtain ⟨T, hTn, hT, hD⟩ := stepA n m hm u 5.2 4.727 0.31 (by linarith) hu (by norm_num)
      (by norm_num; linarith) (by norm_num; linarith) (by norm_num; linarith) (by norm_num; linarith)
      (by norm_num; nlinarith) (by rw [← hu]; norm_num at hk ⊢; nlinarith)
    have hc : (D T : ℝ) ≤ 2 * T := by exact_mod_cast D_le_two_mul T
    have hT' := hT.trans hk
    norm_num at hc hD hT'
    nlinarith
  · have hu2 : 63 * u ≤ u ^ 2 := by nlinarith
    have hu3 : 63 * u ^ 2 ≤ u ^ 3 := by nlinarith [mul_nonneg (sq_nonneg u) (sub_nonneg.2 h')]
    obtain ⟨m, hm, m1, m2⟩ := gap_big hS (u ^ 2 / 5.2) (by norm_num; nlinarith)
    norm_num at m1 m2
    have hmu : (0.26 * u + 1 / 2) * (m : ℝ) ≤ (0.26 * u + 1 / 2) * (u ^ 2 / 5.068) := by
      have : (0 : ℝ) ≤ 0.26 * u + 1 / 2 := by linarith
      apply mul_le_mul_of_nonneg_left _ this
      norm_num; linarith
    have hk : (0.26 * u + 1 / 2) * (m : ℝ) + 1 ≤ 0.376 ^ 3 * u ^ 3 := by
      norm_num at hmu ⊢; nlinarith
    obtain ⟨T, hTn, hT, hD⟩ := stepA n m hm u 5.2 5.068 0.26 (by linarith) hu (by norm_num)
      (by norm_num; linarith) (by norm_num; linarith) (by norm_num; linarith) (by norm_num; linarith)
      (by norm_num; nlinarith) (by rw [← hu]; norm_num at hk ⊢; nlinarith)
    have hc := corner 64 0.376 u T (by norm_num) (by norm_num) hu0 (ih T hTn) (hT.trans hk)
    norm_num at hc hD
    nlinarith

/-- Main theorem, given Schoenfeld's 1976 theorem on gaps between primes. -/
theorem dominating_64 (hS : Schoenfeld) (n : ℕ) : (D n : ℝ) ≤ 64 * (n : ℝ) ^ (2 / 3 : ℝ) := by
  obtain ⟨u, hu0, hu⟩ := exists_cbrt n
  rw [← sq_eq_rpow n u hu0 hu]; exact aux64 hS n u hu0 hu

#print axioms dominating_240
#print axioms dominating_64
