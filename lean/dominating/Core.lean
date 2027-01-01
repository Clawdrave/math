import Mathlib.NumberTheory.DiophantineApproximation.Basic
import Mathlib.RingTheory.Int.Basic
import Mathlib.Data.Nat.Prime.Int
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum

set_option maxHeartbeats 2000000 in
/-- Key lemma, in coordinates where the nearest array corner is the origin.
The array is `{(i m, j m) : 0 ≤ i, j ≤ L}`. If `Y` is large enough, the cell `(X, Y)` is on a
line through two different array points. -/
theorem core (m : ℕ) (hm : m.Prime) (L : ℕ) (X Y : ℤ)
    (hX : -(m : ℝ) / 2 ≤ X) (hXY : X ≤ Y) (hY : (Y : ℝ) ≤ L * m / 2)
    (hτ : 25 / 4 * (m : ℝ) ^ 3 ≤ Y * (L * m - Y)) (hL : 2 * (L : ℝ) < 5 * m) :
    ∃ i j i' j' : ℤ, (0 ≤ i ∧ i ≤ L) ∧ (0 ≤ j ∧ j ≤ L) ∧ (0 ≤ i' ∧ i' ≤ L) ∧ (0 ≤ j' ∧ j' ≤ L) ∧
      (i, j) ≠ (i', j') ∧ (i * m - X) * (j' * m - Y) = (i' * m - X) * (j * m - Y) := by
  have hm2 : (2 : ℝ) ≤ m := by exact_mod_cast hm.two_le
  have hm0 : (0 : ℝ) < m := by linarith
  have hmZ : (0 : ℤ) < m := by exact_mod_cast hm.pos
  have hpZ : Prime (m : ℤ) := Nat.prime_iff_prime_int.mp hm
  have hXYr : (X : ℝ) ≤ Y := by exact_mod_cast hXY
  have hL0 : (0 : ℝ) ≤ L := Nat.cast_nonneg L
  have hYpos : (0 : ℝ) < Y := by
    by_contra h
    push Not at h
    have h1 : (0 : ℝ) ≤ L * m - Y := by nlinarith
    have h2 : (Y : ℝ) * (L * m - Y) ≤ 0 := mul_nonpos_of_nonpos_of_nonneg h h1
    have h3 : (0 : ℝ) < 25 / 4 * (m : ℝ) ^ 3 := by positivity
    linarith
  have hLpos : (0 : ℝ) < L := by
    rcases hL0.lt_or_eq with h | h
    · exact h
    · rw [← h, zero_mul, zero_div] at hY; linarith
  have hL1 : (1 : ℤ) ≤ L := by
    have : 0 < L := by exact_mod_cast hLpos
    exact_mod_cast this
  by_cases hdiv : (m : ℤ) ∣ X
  · -- the vertical line through the cell
    obtain ⟨c, hc⟩ := hdiv
    have hc0 : 0 ≤ c := by
      by_contra h
      push Not at h
      have h1 : c ≤ -1 := by omega
      have h2 : X ≤ -m := by rw [hc]; nlinarith
      have h3 : (X : ℝ) ≤ -m := by exact_mod_cast h2
      linarith
    have hcL : c ≤ L := by
      have h1 : (c : ℝ) * m ≤ L * m := by
        have : (X : ℝ) = m * c := by exact_mod_cast hc
        nlinarith
      have : (c : ℝ) ≤ L := le_of_mul_le_mul_right h1 hm0
      exact_mod_cast this
    refine ⟨c, 0, c, 1, ⟨hc0, hcL⟩, ⟨le_refl _, by omega⟩, ⟨hc0, hcL⟩, ⟨by omega, hL1⟩, by simp, ?_⟩
    rw [hc]; ring
  · -- scaled coordinates
    obtain ⟨y, hy⟩ : ∃ y : ℝ, (Y : ℝ) = y * m := ⟨Y / m, by field_simp⟩
    have hy0 : 0 < y := by
      rw [hy] at hYpos; exact (mul_pos_iff_of_pos_right hm0).1 hYpos
    have hyL : y ≤ L / 2 := by
      have : y * m ≤ (L / 2) * m := by rw [← hy]; linarith
      exact le_of_mul_le_mul_right this hm0
    have hprod : 25 / 4 * (m : ℝ) ≤ y * (L - y) := by
      have h1 : 25 / 4 * (m : ℝ) * (m ^ 2) ≤ y * (L - y) * (m ^ 2) := by
        rw [hy] at hτ; nlinarith
      exact le_of_mul_le_mul_right h1 (by positivity)
    obtain ⟨R, hR⟩ : ∃ R : ℝ, R = 2 * (L - y) / 5 := ⟨_, rfl⟩
    obtain ⟨p, hp⟩ : ∃ p : ℝ, p = 2 * y / 5 := ⟨_, rfl⟩
    have hp0 : 0 < p := by rw [hp]; positivity
    have hpR : p ≤ R := by rw [hp, hR]; linarith
    have hR0 : 0 < R := lt_of_lt_of_le hp0 hpR
    have hRp : (m : ℝ) ≤ R * p := by rw [hR, hp]; nlinarith
    have hR1 : 1 ≤ R := by nlinarith
    have hRm : R < m := by rw [hR]; linarith
    obtain ⟨σ, hσ⟩ : ∃ σ : ℝ, σ * R = R - p := ⟨(R - p) / R, by field_simp⟩
    have hσ0 : 0 ≤ σ := by
      by_contra h
      push Not at h
      nlinarith
    -- slope of the cell modulo m
    obtain ⟨u, v, huv⟩ : IsCoprime X (m : ℤ) :=
      ((Prime.coprime_iff_not_dvd hpZ).2 hdiv).symm
    obtain ⟨k, hk⟩ : ∃ k : ℤ, k = Y * u := ⟨_, rfl⟩
    have hkX : Y - k * X = m * (Y * v) := by rw [hk]; linear_combination (-Y) * huv
    -- Dirichlet's approximation theorem replaces Minkowski's theorem
    have hn : 0 < ⌊R⌋₊ := Nat.floor_pos.2 hR1
    obtain ⟨j, a, ha0, han, hja⟩ := Real.exists_int_int_abs_mul_sub_le ((k - σ) / m) hn
    have haR : (a : ℝ) ≤ R := by
      have h1 : (a : ℝ) ≤ (⌊R⌋₊ : ℝ) := by exact_mod_cast han
      exact h1.trans (Nat.floor_le hR0.le)
    have ha1 : (1 : ℝ) ≤ a := by exact_mod_cast ha0
    obtain ⟨b, hb⟩ : ∃ b : ℤ, b = a * k - m * j := ⟨_, rfl⟩
    have hbσ : |(b : ℝ) - σ * a| ≤ p := by
      have h1 : (b : ℝ) - σ * a = m * (a * ((k - σ) / m) - j) := by
        rw [hb]; push_cast; field_simp; ring
      have h2 : R < (⌊R⌋₊ : ℝ) + 1 := Nat.lt_floor_add_one R
      rw [h1, abs_mul, abs_of_pos hm0]
      calc (m : ℝ) * |a * ((k - σ) / m) - j| ≤ m * (1 / ((⌊R⌋₊ : ℝ) + 1)) :=
            mul_le_mul_of_nonneg_left hja hm0.le
        _ ≤ m * (1 / R) := by gcongr
        _ ≤ p := by rw [mul_one_div, div_le_iff₀ hR0]; linarith
    obtain ⟨hb1, hb2⟩ := abs_le.1 hbσ
    have hbR : (b : ℝ) ≤ R := by nlinarith
    have hbp : -p ≤ (b : ℝ) := by nlinarith
    have ham : ¬ (m : ℤ) ∣ a := by
      intro h
      have h1 : (m : ℤ) ≤ a := Int.le_of_dvd ha0 h
      have h2 : (m : ℝ) ≤ a := by exact_mod_cast h1
      linarith
    obtain ⟨u', v', huv'⟩ : IsCoprime a (m : ℤ) :=
      ((Prime.coprime_iff_not_dvd hpZ).2 ham).symm
    obtain ⟨t₀, ht₀⟩ : ∃ t₀ : ℤ, t₀ = -X * u' := ⟨_, rfl⟩
    -- first hit after t = m/2
    obtain ⟨z, hz⟩ : ∃ z : ℤ, z = ⌈((m : ℝ) / 2 - t₀) / m⌉ := ⟨_, rfl⟩
    have hz1 : (m : ℝ) / 2 - t₀ ≤ z * m := by
      have := Int.le_ceil (((m : ℝ) / 2 - t₀) / m)
      rw [← hz, div_le_iff₀ hm0] at this; exact this
    have hz2 : (z : ℝ) * m < (m : ℝ) / 2 - t₀ + m := by
      have := Int.ceil_lt_add_one (((m : ℝ) / 2 - t₀) / m)
      rw [← hz, ← sub_lt_iff_lt_add, lt_div_iff₀ hm0] at this; linarith
    have key : ∀ t : ℤ, (∃ w : ℤ, t = t₀ + m * w) → (m : ℝ) / 2 ≤ t → (t : ℝ) ≤ 5 / 2 * m →
        ∃ i j : ℤ, (0 ≤ i ∧ i ≤ L) ∧ (0 ≤ j ∧ j ≤ L) ∧ i * m - X = t * a ∧ j * m - Y = t * b := by
      rintro t ⟨w, hw⟩ h1 h2
      have ht0 : (0 : ℝ) < t := by linarith
      have e1 : (X * v' + w * a) * m - X = t * a := by
        rw [hw, ht₀]; linear_combination X * huv'
      have e2 : (Y * v + k * (X * v' + w * a) - t * j) * m - Y = t * b := by
        rw [hb]; linear_combination (-1) * hkX + k * e1
      have r1 : ((X * v' + w * a : ℤ) : ℝ) * m = X + t * a := by
        have : ((X * v' + w * a : ℤ) : ℝ) * m - X = t * a := by exact_mod_cast e1
        linarith
      have r2 : ((Y * v + k * (X * v' + w * a) - t * j : ℤ) : ℝ) * m = Y + t * b := by
        have : ((Y * v + k * (X * v' + w * a) - t * j : ℤ) : ℝ) * m - Y = t * b := by
          exact_mod_cast e2
        linarith
      have hRL : 5 / 2 * (m : ℝ) * R = L * m - Y := by rw [hR, hy]; ring
      have hpY : 5 / 2 * (m : ℝ) * p = Y := by rw [hp, hy]; ring
      have inbox : ∀ (c : ℤ) (s : ℝ), (c : ℝ) * m = s → 0 ≤ s → s ≤ L * m → 0 ≤ c ∧ c ≤ L := by
        intro c s hcs hs0 hsL
        constructor
        · have : (0 : ℝ) ≤ c := by
            by_contra h; push Not at h; nlinarith
          exact_mod_cast this
        · have : (c : ℝ) ≤ L := le_of_mul_le_mul_right (by rw [hcs]; exact hsL) hm0
          exact_mod_cast this
      refine ⟨_, _, inbox _ _ r1 ?_ ?_, inbox _ _ r2 ?_ ?_, e1, e2⟩
      · nlinarith
      · have : (t : ℝ) * a ≤ 5 / 2 * m * R := by gcongr
        linarith
      · by_cases hb0 : (0 : ℝ) ≤ b
        · positivity
        · push Not at hb0
          have : (t : ℝ) * (-b) ≤ 5 / 2 * m * p := by
            apply mul_le_mul h2 (by linarith) (by linarith) (by positivity)
          linarith
      · by_cases hb0 : (0 : ℝ) ≤ b
        · have : (t : ℝ) * b ≤ 5 / 2 * m * R := by gcongr
          linarith
        · push Not at hb0
          have h3 : (t : ℝ) * b ≤ 0 := mul_nonpos_of_nonneg_of_nonpos ht0.le hb0.le
          have h4 : (0 : ℝ) ≤ L * m := by positivity
          linarith
    have hmt : ((t₀ + m * z : ℤ) : ℝ) = t₀ + z * m := by push_cast; ring
    have hmt' : ((t₀ + m * (z + 1) : ℤ) : ℝ) = t₀ + z * m + m := by push_cast; ring
    obtain ⟨i, j₁, hi, hj, e1, e2⟩ := key (t₀ + m * z) ⟨z, rfl⟩
      (by rw [hmt]; linarith) (by rw [hmt]; linarith)
    obtain ⟨i', j', hi', hj', e1', e2'⟩ := key (t₀ + m * (z + 1)) ⟨z + 1, rfl⟩
      (by rw [hmt']; linarith) (by rw [hmt']; linarith)
    refine ⟨i, j₁, i', j', hi, hj, hi', hj', ?_, ?_⟩
    · intro h
      have h1 : i = i' := (Prod.mk.inj h).1
      have h2 : (m : ℤ) * a = 0 := by rw [h1] at e1; linear_combination e1 - e1'
      rcases mul_eq_zero.1 h2 with h3 | h3 <;> omega
    · rw [e1, e2, e1', e2']; ring
#print axioms core
