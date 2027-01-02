import Defs

open Finset

namespace Alon

/-- A short direction, by the pigeonhole principle. -/
theorem short {d p : ℕ} [hp : Fact p.Prime] (A : Fin d → ℕ) (hA : ∀ i, 0 < A i)
    (hAp : ∀ i, A i ≤ p * p) (hW : (2 * (p * p)) ^ d < p * ∏ i, A i)
    (x : Fin d → ℤ) (hx : ∃ i, (x i : ZMod p) ≠ 0) :
    ∃ v : Fin d → ℤ, v ≠ 0 ∧ (∃ s : ZMod p, s ≠ 0 ∧ ∀ i, (v i : ZMod p) = s * x i) ∧
      ∀ i, p * |v i| < A i := by
  classical
  have hp0 : 0 < p := hp.out.pos
  let f : ZMod p → (Fin d → ℕ) := fun s i => (s * x i).val * p / A i
  let T : Finset (Fin d → ℕ) := Fintype.piFinset fun i => range (p * p / A i + 1)
  have hT : T.card < (univ : Finset (ZMod p)).card := by
    have h1 : T.card = ∏ i, (p * p / A i + 1) := by simp [T]
    have h2 : (∏ i, (p * p / A i + 1)) * ∏ i, A i ≤ (2 * (p * p)) ^ d := by
      rw [← prod_mul_distrib]
      calc ∏ i, ((p * p / A i + 1) * A i) ≤ ∏ _i : Fin d, 2 * (p * p) := by
            apply prod_le_prod
            intro i _
            have := Nat.div_mul_le_self (p * p) (A i)
            have := hAp i
            nlinarith
        _ = _ := by simp
    have h3 : 0 < ∏ i, A i := prod_pos fun i _ => hA i
    rw [h1, card_univ, ZMod.card]
    exact lt_of_mul_lt_mul_right (lt_of_le_of_lt h2 hW) h3.le
  obtain ⟨a, -, b, -, hab, hf⟩ := exists_ne_map_eq_of_card_lt_of_maps_to hT (f := f) (by
    intro s _
    simp only [T, f, Finset.mem_coe, Fintype.mem_piFinset, mem_range]
    intro i
    exact Nat.lt_succ_of_le (Nat.div_le_div_right (Nat.mul_le_mul_right _ (ZMod.val_lt _).le)))
  have hmod : ∀ i, ((((a * x i).val : ℤ) - ((b * x i).val : ℤ) : ℤ) : ZMod p) = (a - b) * x i := by
    intro i
    push_cast
    rw [ZMod.natCast_zmod_val, ZMod.natCast_zmod_val]
    ring
  refine ⟨fun i => ((a * x i).val : ℤ) - ((b * x i).val : ℤ), ?_,
    ⟨a - b, sub_ne_zero.mpr hab, hmod⟩, fun i => ?_⟩
  · intro h
    obtain ⟨i, hi⟩ := hx
    have h1 := hmod i
    have h2 := congrFun h i
    simp only [Pi.zero_apply] at h2
    rw [h2] at h1
    simp only [Int.cast_zero] at h1
    exact mul_ne_zero (sub_ne_zero.mpr hab) hi h1.symm
  · have h1 : (a * x i).val * p / A i = (b * x i).val * p / A i := congrFun hf i
    have h2 := Nat.div_add_mod ((a * x i).val * p) (A i)
    have h3 := Nat.div_add_mod ((b * x i).val * p) (A i)
    have h4 := Nat.mod_lt ((a * x i).val * p) (hA i)
    have h5 := Nat.mod_lt ((b * x i).val * p) (hA i)
    rw [h1] at h2
    have hpp : (p : ℤ) * |((a * x i).val : ℤ) - ((b * x i).val : ℤ)|
        = |((a * x i).val : ℤ) * p - ((b * x i).val : ℤ) * p| := by
      rw [← sub_mul, abs_mul, abs_of_nonneg (by positivity : (0 : ℤ) ≤ p)]
      ring
    simp only
    rw [hpp, abs_lt]
    zify at h2 h3 h4 h5
    have h6 : (0 : ℤ) ≤ ((a * x i).val * p : ℤ) % A i := by
      apply Int.emod_nonneg; have := hA i; omega
    have h7 : (0 : ℤ) ≤ ((b * x i).val * p : ℤ) % A i := by
      apply Int.emod_nonneg; have := hA i; omega
    constructor <;> linarith

/-- The chosen points for one dyadic box: multiples of `p` with coordinates below `3 A i`. -/
def box (d n p : ℕ) (A : Fin d → ℕ) : Finset (Fin d → ℤ) :=
  (cube d n).filter fun y => ∀ i, (p : ℤ) ∣ y i ∧ y i ≤ 3 * A i

theorem box_covers {d n p : ℕ} [hp : Fact p.Prime] (A : Fin d → ℕ) (hA : ∀ i, 0 < A i)
    (hAp : ∀ i, A i ≤ p * p) (hW : (2 * (p * p)) ^ d < p * ∏ i, A i)
    (x : Fin d → ℤ) (h1 : ∀ i, (A i : ℤ) ≤ x i) (h2 : ∀ i, x i < 2 * A i)
    (h3 : ∀ i, 2 * x i ≤ n + 1) : Covered (box d n p A) x := by
  have hA' : ∀ i, (0 : ℤ) < A i := fun i => by exact_mod_cast hA i
  by_cases hx : ∃ i, (x i : ZMod p) ≠ 0
  · obtain ⟨v, hv0, ⟨s, hs, hv⟩, hsh⟩ := short A hA hAp hW x hx
    obtain ⟨u, hu0, hup, hu⟩ := time (p := p) x 0 v (-s) (neg_ne_zero.mpr hs) (by
      intro i; rw [hv i]; simp)
    have key : ∀ k : ℤ, |k| ≤ p → (∀ i, (p : ℤ) ∣ x i + k * v i) →
        (fun i => x i + k * v i) ∈ box d n p A := by
      intro k hk hd
      have hb : ∀ i, |k * v i| < A i := fun i => by
        rw [abs_mul]
        exact lt_of_le_of_lt (mul_le_mul_of_nonneg_right hk (abs_nonneg _)) (hsh i)
      simp only [box, mem_filter, mem_cube]
      refine ⟨fun i => ?_, fun i => ⟨hd i, ?_⟩⟩
      · have := abs_lt.mp (hb i); have := h1 i; have := h3 i
        constructor <;> omega
      · have := abs_lt.mp (hb i); have := h2 i
        omega
    have hu' : ∀ i, (p : ℤ) ∣ x i + (u : ℤ) * v i := fun i => by simpa using hu i
    refine covered_of_times (t₁ := u) (t₂ := (u : ℤ) - p) ?_ hv0 (key _ ?_ hu') (key _ ?_ ?_)
    · have : (0 : ℤ) < p := by exact_mod_cast hp.out.pos
      omega
    · rw [abs_of_nonneg (by positivity)]; exact_mod_cast hup.le
    · rw [abs_le]; constructor <;> omega
    · intro i
      have h := dvd_sub (hu' i) (Dvd.intro (v i) rfl : (p : ℤ) ∣ p * v i)
      have e : x i + ((u : ℤ) - p) * v i = x i + u * v i - p * v i := by ring
      rw [e]; exact h
  · push Not at hx
    left
    simp only [box, mem_filter, mem_cube]
    refine ⟨fun i => ?_, fun i => ⟨(ZMod.intCast_zmod_eq_zero_iff_dvd _ _).mp (hx i), ?_⟩⟩
    · have := h1 i; have := h3 i; have := hA' i; constructor <;> omega
    · have := h2 i; have := hA' i; omega

theorem card_mult_le (p M : ℕ) (hp : 0 < p) :
    ((Icc 1 (M : ℤ)).filter fun y => (p : ℤ) ∣ y).card ≤ M / p := by
  have : ((Icc 1 (M : ℤ)).filter fun y => (p : ℤ) ∣ y) ⊆
      (Icc 1 (M / p)).image fun k : ℕ => (p : ℤ) * k := by
    intro y hy
    simp only [mem_filter, mem_Icc] at hy
    obtain ⟨⟨h1, h2⟩, k, rfl⟩ := hy
    have hp' : (0 : ℤ) < p := by exact_mod_cast hp
    have hk : 0 < k := by
      by_contra h
      push Not at h
      nlinarith
    lift k to ℕ using hk.le
    simp only [mem_image, mem_Icc]
    refine ⟨k, ⟨by omega, ?_⟩, rfl⟩
    rw [Nat.le_div_iff_mul_le hp]
    have : (p : ℤ) * k ≤ M := h2
    rw [mul_comm]; exact_mod_cast this
  calc _ ≤ _ := card_le_card this
    _ ≤ (Icc 1 (M / p)).card := card_image_le
    _ = M / p := by simp

theorem card_box_le (d n p : ℕ) (A : Fin d → ℕ) (hp : 0 < p) :
    (box d n p A).card ≤ ∏ i, (3 * A i / p) := by
  have : box d n p A ⊆ Fintype.piFinset fun i =>
      (Icc 1 ((3 * A i : ℕ) : ℤ)).filter fun y => (p : ℤ) ∣ y := by
    intro y hy
    simp only [box, mem_filter, mem_cube] at hy
    simp only [Fintype.mem_piFinset, mem_filter, mem_Icc]
    intro i
    refine ⟨⟨(hy.1 i).1, ?_⟩, (hy.2 i).1⟩
    push_cast
    exact (hy.2 i).2
  refine (card_le_card this).trans ?_
  rw [Fintype.card_piFinset]
  exact prod_le_prod fun i _ => card_mult_le p _ hp

end Alon
