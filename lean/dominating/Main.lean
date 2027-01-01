import Core
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Data.Finset.Prod
import Mathlib.Order.Interval.Finset.Basic
import Mathlib.Data.Int.Interval
import Mathlib.Tactic.IntervalCases

open Finset

/-- The `n × n` grid. -/
def grid (n : ℕ) : Finset (ℤ × ℤ) := Ico 0 (n : ℤ) ×ˢ Ico 0 (n : ℤ)

/-- `p`, `q`, `r` are on one straight line. -/
def OnLine (p q r : ℤ × ℤ) : Prop := (p.1 - q.1) * (r.2 - q.2) = (r.1 - q.1) * (p.2 - q.2)

/-- `q` is chosen, or is on a line through two different chosen points. -/
def Covered (S : Finset (ℤ × ℤ)) (q : ℤ × ℤ) : Prop :=
  q ∈ S ∨ ∃ p ∈ S, ∃ r ∈ S, p ≠ r ∧ OnLine p q r

/-- `S` is a set of grid points that covers the whole grid. -/
def Dominates (n : ℕ) (S : Finset (ℤ × ℤ)) : Prop := S ⊆ grid n ∧ ∀ q ∈ grid n, Covered S q

/-- The fewest points that cover the `n × n` grid. -/
noncomputable def D (n : ℕ) : ℕ := sInf {k | ∃ S, Dominates n S ∧ S.card = k}

theorem mem_grid {n : ℕ} {q : ℤ × ℤ} : q ∈ grid n ↔ (0 ≤ q.1 ∧ q.1 < n) ∧ (0 ≤ q.2 ∧ q.2 < n) := by
  simp [grid]

theorem D_le {n : ℕ} {S : Finset (ℤ × ℤ)} (h : Dominates n S) : D n ≤ S.card :=
  Nat.sInf_le ⟨S, h, rfl⟩

theorem D_spec (n : ℕ) : ∃ S, Dominates n S ∧ S.card = D n :=
  Nat.sInf_mem (s := {k | ∃ S, Dominates n S ∧ S.card = k})
    ⟨(grid n).card, grid n, ⟨Subset.refl _, fun _ hq => Or.inl hq⟩, rfl⟩

theorem D_le_sq (n : ℕ) : D n ≤ n * n := by
  have h := D_le (n := n) (S := grid n) ⟨Subset.refl _, fun _ hq => Or.inl hq⟩
  simpa [grid] using h

/-- One coordinate of a cell, measured from the nearer side of the array. -/
theorem axis (n m L T : ℕ) (h1 : L * m + 1 ≤ n) (h2 : n ≤ L * m + m) (o : ℤ)
    (ho : o = ((n : ℤ) - 1 - L * m) / 2) (x : ℤ) (hx0 : 0 ≤ x) (hxn : x < n) :
    ∃ e c X : ℤ, (e = 1 ∨ e = -1) ∧ x = c + e * X ∧ -(m : ℤ) ≤ 2 * X ∧ 2 * X ≤ L * m ∧
      (∀ i : ℤ, 0 ≤ i → i ≤ L → ∃ i' : ℤ, 0 ≤ i' ∧ i' ≤ L ∧ c + e * (i * m) = o + i' * m) ∧
      (2 * X < 2 * T - m → ∃ (s : Bool) (x' : ℤ), 0 ≤ x' ∧ x' < T ∧
        x = if s then (n : ℤ) - 1 - x' else x') := by
  have h1' : (L : ℤ) * m + 1 ≤ n := by exact_mod_cast h1
  have h2' : (n : ℤ) ≤ L * m + m := by exact_mod_cast h2
  obtain ⟨P, hP⟩ : ∃ P : ℤ, P = L * m := ⟨_, rfl⟩
  rw [← hP] at h1' h2' ho
  by_cases h : 2 * (x - o) ≤ P
  · refine ⟨1, o, x - o, Or.inl rfl, by ring, by omega, by rw [← hP]; exact h, ?_, ?_⟩
    · intro i hi0 hiL; exact ⟨i, hi0, hiL, by ring⟩
    · intro hT; exact ⟨false, x, hx0, by omega, by simp⟩
  · refine ⟨-1, o + P, o + P - x, Or.inr rfl, by ring, by omega, by rw [← hP]; omega, ?_, ?_⟩
    · intro i hi0 hiL; exact ⟨L - i, by omega, by omega, by rw [hP]; ring⟩
    · intro hT; exact ⟨true, n - 1 - x, by omega, by omega, by simp⟩

/-- `core` for either order of the two coordinates. -/
theorem core_symm (m : ℕ) (hm : m.Prime) (L : ℕ) (X Y : ℤ) (t : ℝ)
    (hX : -(m : ℤ) ≤ 2 * X) (hX' : 2 * X ≤ L * m) (hY : -(m : ℤ) ≤ 2 * Y) (hY' : 2 * Y ≤ L * m)
    (ht : 25 / 4 * (m : ℝ) ^ 3 ≤ t * (L * m - t)) (hL : 2 * (L : ℝ) < 5 * m)
    (hbig : t ≤ X ∨ t ≤ Y) :
    ∃ i j i' j' : ℤ, (0 ≤ i ∧ i ≤ L) ∧ (0 ≤ j ∧ j ≤ L) ∧ (0 ≤ i' ∧ i' ≤ L) ∧ (0 ≤ j' ∧ j' ≤ L) ∧
      (i, j) ≠ (i', j') ∧ (i * m - X) * (j' * m - Y) = (i' * m - X) * (j * m - Y) := by
  have a1 : -(m : ℝ) ≤ 2 * X := by exact_mod_cast hX
  have a2 : 2 * (X : ℝ) ≤ L * m := by exact_mod_cast hX'
  have a3 : -(m : ℝ) ≤ 2 * Y := by exact_mod_cast hY
  have a4 : 2 * (Y : ℝ) ≤ L * m := by exact_mod_cast hY'
  have mono : ∀ z : ℝ, t ≤ z → 2 * z ≤ L * m → 25 / 4 * (m : ℝ) ^ 3 ≤ z * (L * m - z) := by
    intro z h1 h2
    have : 0 ≤ (z - t) * (L * m - z - t) := mul_nonneg (by linarith) (by linarith)
    nlinarith
  rcases le_total X Y with h | h
  · have h' : (X : ℝ) ≤ Y := by exact_mod_cast h
    have hb : t ≤ Y := by rcases hbig with h1 | h1 <;> linarith
    exact core m hm L X Y (by linarith) h (by linarith) (mono _ hb a4) hL
  · have h' : (Y : ℝ) ≤ X := by exact_mod_cast h
    have hb : t ≤ X := by rcases hbig with h1 | h1 <;> linarith
    obtain ⟨i, j, i', j', hi, hj, hi', hj', hne, he⟩ :=
      core m hm L Y X (by linarith) h (by linarith) (mono _ hb a2) hL
    refine ⟨j, i, j', i', hj, hi, hj', hi', ?_, by linear_combination -he⟩
    intro hh; apply hne
    have := Prod.mk.inj hh
    rw [this.1, this.2]

/-- Array plus four corner patches. -/
theorem step (n m L T : ℕ) (hm : m.Prime) (h1 : L * m + 1 ≤ n) (h2 : n ≤ L * m + m)
    (hL : 2 * (L : ℝ) < 5 * m) (hTn : T ≤ n)
    (hT : 25 / 4 * (m : ℝ) ^ 3 ≤ (T - m / 2) * (L * m - (T - m / 2))) :
    D n ≤ (L + 1) ^ 2 + 4 * D T := by
  classical
  obtain ⟨S, ⟨hSg, hSc⟩, hScard⟩ := D_spec T
  obtain ⟨o, ho⟩ : ∃ o : ℤ, o = ((n : ℤ) - 1 - L * m) / 2 := ⟨_, rfl⟩
  have hmZ : (0 : ℤ) < m := by exact_mod_cast hm.pos
  have h1' : (L : ℤ) * m + 1 ≤ n := by exact_mod_cast h1
  have hTn' : (T : ℤ) ≤ n := by exact_mod_cast hTn
  let f : ℤ × ℤ → ℤ × ℤ := fun p => (o + p.1 * m, o + p.2 * m)
  let φ : Bool → ℤ → ℤ := fun s x => if s then (n : ℤ) - 1 - x else x
  let g : (ℤ × ℤ) × (Bool × Bool) → ℤ × ℤ := fun p => (φ p.2.1 p.1.1, φ p.2.2 p.1.2)
  let A := (Ico (0 : ℤ) (L + 1) ×ˢ Ico (0 : ℤ) (L + 1)).image f
  let C := (S ×ˢ (univ : Finset (Bool × Bool))).image g
  have hA : A.card ≤ (L + 1) ^ 2 := by
    refine card_image_le.trans (le_of_eq ?_)
    rw [card_product, Int.card_Ico]
    have : ((L : ℤ) + 1 - 0).toNat = L + 1 := by omega
    rw [this]; ring
  have hC : C.card ≤ 4 * D T := by
    refine card_image_le.trans (le_of_eq ?_)
    rw [card_product, hScard]; simp; ring
  have memA : ∀ i j : ℤ, 0 ≤ i → i ≤ L → 0 ≤ j → j ≤ L → (o + i * m, o + j * m) ∈ A := by
    intro i j a b c d
    exact mem_image.2 ⟨(i, j), by simp; omega, rfl⟩
  have memC : ∀ p ∈ S, ∀ s t : Bool, (φ s p.1, φ t p.2) ∈ C := by
    intro p hp s t
    exact mem_image.2 ⟨(p, (s, t)), by simp [hp], rfl⟩
  have hdom : Dominates n (A ∪ C) := by
    constructor
    · intro q hq
      rcases mem_union.1 hq with h | h
      · obtain ⟨⟨i, j⟩, hij, rfl⟩ := mem_image.1 h
        simp only [mem_product, mem_Ico] at hij
        have b1 : 0 ≤ i * (m : ℤ) := mul_nonneg hij.1.1 hmZ.le
        have b2 : i * (m : ℤ) ≤ L * m := mul_le_mul_of_nonneg_right (by omega) hmZ.le
        have b3 : 0 ≤ j * (m : ℤ) := mul_nonneg hij.2.1 hmZ.le
        have b4 : j * (m : ℤ) ≤ L * m := mul_le_mul_of_nonneg_right (by omega) hmZ.le
        rw [mem_grid]
        show (0 ≤ o + i * (m : ℤ) ∧ o + i * (m : ℤ) < n) ∧ (0 ≤ o + j * (m : ℤ) ∧ o + j * (m : ℤ) < n)
        generalize i * (m : ℤ) = I at *
        generalize j * (m : ℤ) = J at *
        generalize (L : ℤ) * m = P at *
        omega
      · obtain ⟨⟨p, s, t⟩, hp, rfl⟩ := mem_image.1 h
        have hp' := mem_grid.1 (hSg (mem_product.1 hp).1)
        simp only at hp'
        rw [mem_grid]
        cases s <;> cases t <;> simp [g, φ] <;> omega
    · intro q hq
      obtain ⟨⟨hx0, hxn⟩, hy0, hyn⟩ := mem_grid.1 hq
      obtain ⟨e, c, X, he, hxX, hX1, hX2, hXA, hXc⟩ := axis n m L T h1 h2 o ho q.1 hx0 hxn
      obtain ⟨e', c', Y, he', hyY, hY1, hY2, hYA, hYc⟩ := axis n m L T h1 h2 o ho q.2 hy0 hyn
      by_cases hs : 2 * X < 2 * T - m ∧ 2 * Y < 2 * T - m
      · -- a corner cell
        obtain ⟨s, x', hx1, hx2, hx3⟩ := hXc hs.1
        obtain ⟨t, y', hy1, hy2, hy3⟩ := hYc hs.2
        have hqe : q = (φ s x', φ t y') := Prod.ext hx3 hy3
        rcases hSc (x', y') (mem_grid.2 ⟨⟨hx1, hx2⟩, hy1, hy2⟩) with h | ⟨p, hp, r, hr, hne, hl⟩
        · left; rw [hqe]; exact mem_union_right _ (memC _ h s t)
        · right
          refine ⟨_, mem_union_right _ (memC p hp s t), _, mem_union_right _ (memC r hr s t), ?_, ?_⟩
          · intro h; apply hne
            have h3 := (Prod.mk.inj h).1
            have h4 := (Prod.mk.inj h).2
            apply Prod.ext
            · cases s <;> simp [φ] at h3 <;> omega
            · cases t <;> simp [φ] at h4 <;> omega
          · rw [hqe]; unfold OnLine at hl ⊢
            cases s <;> cases t <;> simp only [φ, ite_true, ite_false, Bool.false_eq_true] <;>
              simp only at hl
            · linear_combination hl
            · linear_combination -hl
            · linear_combination -hl
            · linear_combination hl
      · -- any other cell is covered by the array
        have hbig : ((T : ℝ) - m / 2) ≤ X ∨ ((T : ℝ) - m / 2) ≤ Y := by
          by_cases h3 : 2 * X < 2 * (T : ℤ) - m
          · right
            have h4 : 2 * (T : ℤ) - m ≤ 2 * Y := by
              by_contra h5; exact hs ⟨h3, by omega⟩
            have h6 : 2 * (T : ℝ) - m ≤ 2 * Y := by exact_mod_cast h4
            linarith
          · left
            have h4 : 2 * (T : ℤ) - m ≤ 2 * X := by omega
            have h6 : 2 * (T : ℝ) - m ≤ 2 * X := by exact_mod_cast h4
            linarith
        obtain ⟨i, j, i', j', hi, hj, hi', hj', hne, hl⟩ :=
          core_symm m hm L X Y _ hX1 hX2 hY1 hY2 hT hL hbig
        obtain ⟨a, ha0, haL, ha⟩ := hXA i hi.1 hi.2
        obtain ⟨b, hb0, hbL, hb⟩ := hYA j hj.1 hj.2
        obtain ⟨a', ha0', haL', ha'⟩ := hXA i' hi'.1 hi'.2
        obtain ⟨b', hb0', hbL', hb'⟩ := hYA j' hj'.1 hj'.2
        right
        refine ⟨_, mem_union_left _ (memA a b ha0 haL hb0 hbL),
          _, mem_union_left _ (memA a' b' ha0' haL' hb0' hbL'), ?_, ?_⟩
        · intro h; apply hne
          have h3 := (Prod.mk.inj h).1
          have h4 := (Prod.mk.inj h).2
          rw [← ha, ← ha'] at h3
          rw [← hb, ← hb'] at h4
          have h5 : i * (m : ℤ) = i' * m := by rcases he with rfl | rfl <;> linarith
          have h6 : j * (m : ℤ) = j' * m := by rcases he' with rfl | rfl <;> linarith
          rw [mul_right_cancel₀ hmZ.ne' h5, mul_right_cancel₀ hmZ.ne' h6]
        · unfold OnLine
          simp only
          rw [← ha, ← ha', ← hb, ← hb', hxX, hyY]
          linear_combination (e * e') * hl
  calc D n ≤ (A ∪ C).card := D_le hdom
    _ ≤ A.card + C.card := card_union_le _ _
    _ ≤ _ := Nat.add_le_add hA hC

#print axioms step
