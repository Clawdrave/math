import Defs
import Shift

open Finset

namespace Alon

variable {d p : ℕ} [hp : Fact p.Prime]

/-- Residues of the directions `{1, …, U i}`. -/
def dirs (U : Fin d → ℕ) : Finset (Fin d → ZMod p) :=
  Fintype.piFinset fun i => (Icc 1 (U i)).image (Nat.cast : ℕ → ZMod p)

theorem card_dirs (U : Fin d → ℕ) (hU : ∀ i, U i < p) :
    (dirs (p := p) U).card = ∏ i, U i := by
  rw [dirs, Fintype.card_piFinset]
  refine prod_congr rfl fun i _ => ?_
  rw [card_image_of_injOn]
  · simp
  · intro a ha b hb hab
    simp only [coe_Icc, Set.mem_Icc] at ha hb
    have h := (ZMod.natCast_eq_natCast_iff' a b p).mp hab
    have := hU i
    rwa [Nat.mod_eq_of_lt (by omega), Nat.mod_eq_of_lt (by omega)] at h

/-- A fixed number of shifts is enough: some choice leaves no point bad for all of them. -/
theorem exists_shifts (H : Finset (Fin d → ZMod p)) (X : Finset (Fin d → ℤ)) (ρ K : ℕ)
    (hH : ρ * p ^ d ≤ H.card * p) (hK : X.card < ρ ^ K) :
    ∃ Y : Fin K → (Fin d → ZMod p), ∀ x ∈ X, ∃ k, ¬ Bad H (Y k - fun i => (x i : ZMod p)) := by
  classical
  by_contra hcon
  push Not at hcon
  set B := (univ.filter (Bad H)).card with hB
  have hq : 0 < p ^ d := pow_pos hp.out.pos d
  have h1 : B * ρ ≤ p ^ d := by
    have h := (Nat.mul_le_mul_left B hH).trans (card_bad H)
    have h' : p ^ d * (B * ρ) ≤ p ^ d * p ^ d := by
      calc p ^ d * (B * ρ) = B * (ρ * p ^ d) := by ring
        _ ≤ _ := h
        _ = _ := by ring
    exact Nat.le_of_mul_le_mul_left h' hq
  have hcov : (univ : Finset (Fin K → (Fin d → ZMod p))) ⊆ X.biUnion fun x =>
      Fintype.piFinset fun _ => univ.filter fun y => Bad H (y - fun i => (x i : ZMod p)) := by
    intro Y _
    obtain ⟨x, hx, h⟩ := hcon Y
    simp only [mem_biUnion, Fintype.mem_piFinset, mem_filter, mem_univ, true_and]
    exact ⟨x, hx, h⟩
  have hsh : ∀ x : Fin d → ℤ,
      (univ.filter fun y => Bad H (y - fun i => (x i : ZMod p))).card = B := by
    intro x
    rw [hB]
    refine card_bij (fun y _ => y - fun i => (x i : ZMod p)) ?_ ?_ ?_
    · intro y hy; simpa using hy
    · intro y _ y' _ h; exact sub_left_injective h
    · intro z hz
      exact ⟨z + fun i => (x i : ZMod p), by simpa using hz, by simp⟩
  have h2 : (p ^ d) ^ K ≤ X.card * B ^ K := by
    have h := (card_le_card hcov).trans card_biUnion_le
    simp only [Fintype.card_piFinset, hsh, prod_const, card_univ, Fintype.card_fin, sum_const,
      smul_eq_mul, Fintype.card_fun, ZMod.card] at h
    exact h
  have h3 : X.card * B ^ K * ρ ^ K ≤ X.card * (p ^ d) ^ K := by
    calc X.card * B ^ K * ρ ^ K = X.card * (B * ρ) ^ K := by rw [mul_pow]; ring
      _ ≤ _ := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left h1 K)
  have hQ : 0 < (p ^ d) ^ K := pow_pos hq K
  have h4 : (p ^ d) ^ K * ρ ^ K ≤ (p ^ d) ^ K * X.card := by
    calc _ ≤ X.card * B ^ K * ρ ^ K := Nat.mul_le_mul_right _ h2
      _ ≤ _ := h3
      _ = _ := by ring
  exact absurd (Nat.le_of_mul_le_mul_left h4 hQ) (not_le.mpr hK)

/-- The points of the cube with coordinates at most `M i` in one of the shifted lattices. -/
noncomputable def shifted (K : ℕ) (M : Fin d → ℕ) (Y : Fin K → (Fin d → ZMod p)) :
    Finset (Fin d → ℤ) :=
  univ.biUnion fun k => Fintype.piFinset fun i =>
    (Icc 1 (M i : ℤ)).filter fun y : ℤ => (y : ZMod p) = Y k i

theorem card_class_le (M : ℕ) (c : ZMod p) :
    ((Icc 1 (M : ℤ)).filter fun y : ℤ => (y : ZMod p) = c).card ≤ M / p + 1 := by
  have hp0 : (0 : ℤ) < p := by exact_mod_cast hp.out.pos
  rw [← card_range (M / p + 1)]
  refine card_le_card_of_injOn (fun y => (y / p).toNat) ?_ ?_
  · intro y hy
    simp only [coe_filter, mem_Icc, Set.mem_setOf_eq] at hy
    simp only [coe_range, Set.mem_Iio]
    have h1 : y / p ≤ (M : ℤ) / p := Int.ediv_le_ediv hp0 hy.1.2
    have h2 : ((M / p : ℕ) : ℤ) = (M : ℤ) / p := by push_cast; rfl
    have h3 : 0 ≤ y / p := Int.ediv_nonneg (by omega) hp0.le
    have h4 : (((y / p).toNat : ℕ) : ℤ) ≤ ((M / p : ℕ) : ℤ) := by
      rw [Int.toNat_of_nonneg h3, h2]; exact h1
    exact Nat.lt_succ_of_le (by exact_mod_cast h4)
  · intro y hy z hz h
    simp only [coe_filter, mem_Icc, Set.mem_setOf_eq] at hy hz
    have hy0 : 0 ≤ y / p := Int.ediv_nonneg (by omega) hp0.le
    have hz0 : 0 ≤ z / p := Int.ediv_nonneg (by omega) hp0.le
    have h1 : y / p = z / p := by simp only at h; omega
    have h2 : y % p = z % p := (ZMod.intCast_eq_intCast_iff' y z p).mp (hy.2.trans hz.2.symm)
    rw [← Int.mul_ediv_add_emod y p, ← Int.mul_ediv_add_emod z p, h1, h2]

theorem card_shifted_le (K : ℕ) (M : Fin d → ℕ) (Y : Fin K → (Fin d → ZMod p)) :
    (shifted K M Y).card ≤ K * ∏ i, (M i / p + 1) := by
  refine card_biUnion_le.trans ?_
  have : ∀ k ∈ (univ : Finset (Fin K)), (Fintype.piFinset fun i =>
      (Icc 1 (M i : ℤ)).filter fun y : ℤ => (y : ZMod p) = Y k i).card ≤ ∏ i, (M i / p + 1) := by
    intro k _
    rw [Fintype.card_piFinset]
    exact prod_le_prod fun i _ => card_class_le _ _
  refine (sum_le_card_nsmul _ _ _ this).trans ?_
  simp

/-- The near-a-wall half: shifted lattices cover every `x` with `x i ≤ X i`. -/
theorem near {n : ℕ} (hd : 0 < d) (U X M : Fin d → ℕ) (ρ K : ℕ) (hU : ∀ i, 2 * U i < p)
    (hM : ∀ i, X i + 4 * p * U i ≤ M i) (hMn : ∀ i, M i ≤ n)
    (hρ : ρ * p ^ d ≤ (∏ i, U i) * p) (hK : n ^ d < ρ ^ K) :
    ∃ S ⊆ cube d n, (∀ x ∈ cube d n, (∀ i, x i ≤ X i) → Covered S x) ∧
      S.card ≤ K * ∏ i, (M i / p + 1) := by
  have hp0 : (0 : ℤ) < p := by exact_mod_cast hp.out.pos
  obtain ⟨Y, hY⟩ := exists_shifts (dirs (p := p) U) (cube d n) ρ K
    (by rw [card_dirs U fun i => by have := hU i; omega]; exact hρ) (by rwa [card_cube])
  refine ⟨shifted K M Y, ?_, ?_, card_shifted_le K M Y⟩
  · intro y hy
    simp only [shifted, mem_biUnion, mem_univ, true_and, Fintype.mem_piFinset, mem_filter,
      mem_Icc] at hy
    obtain ⟨k, hk⟩ := hy
    rw [mem_cube]
    intro i
    have h1 := hk i
    have h2 : (M i : ℤ) ≤ n := by exact_mod_cast hMn i
    exact ⟨h1.1.1, h1.1.2.trans h2⟩
  · intro x hx hxX
    obtain ⟨k, hk⟩ := hY x hx
    rw [mem_cube] at hx
    unfold Bad at hk
    push Not at hk
    obtain ⟨h, hh, h', hh', s, hs⟩ := hk
    simp only [dirs, Fintype.mem_piFinset, mem_image, mem_Icc] at hh hh'
    choose a ha ha' using hh
    choose b hb hb' using hh'
    let v : Fin d → ℤ := fun i => (a i : ℤ) + b i
    let y : Fin d → ℤ := fun i => ((Y k i).val : ℤ)
    have hv : ∀ i, (v i : ZMod p) = s * ((y i : ZMod p) - x i) := by
      intro i
      have e := congrFun hs i
      simp only [Pi.add_apply, Pi.smul_apply, Pi.sub_apply, smul_eq_mul] at e
      simp only [v, y]
      push_cast
      rw [ha' i, hb' i, e, ZMod.natCast_zmod_val]
    have hs0 : s ≠ 0 := by
      rintro rfl
      have h1 := hv ⟨0, hd⟩
      rw [zero_mul, ZMod.intCast_zmod_eq_zero_iff_dvd] at h1
      have h2 := Int.le_of_dvd (by have := ha ⟨0, hd⟩; simp only [v]; omega) h1
      have := ha ⟨0, hd⟩; have := hb ⟨0, hd⟩; have := hU ⟨0, hd⟩
      simp only [v] at h2
      omega
    obtain ⟨u, hu0, hup, hu⟩ := time (p := p) x y v s hs0 hv
    have key : ∀ m : ℤ, 0 ≤ m → m ≤ 2 * p → (∀ i, (p : ℤ) ∣ x i + m * v i - y i) →
        (fun i => x i + m * v i) ∈ shifted K M Y := by
      intro m hm0 hm hdv
      simp only [shifted, mem_biUnion, mem_univ, true_and, Fintype.mem_piFinset, mem_filter,
        mem_Icc]
      refine ⟨k, fun i => ⟨⟨?_, ?_⟩, ?_⟩⟩
      · have h1 := (hx i).1
        have h2 : 0 ≤ v i := by simp only [v]; positivity
        have := mul_nonneg hm0 h2
        linarith
      · have h1 := hxX i
        have h2 : v i ≤ 2 * U i := by
          have := ha i; have := hb i; simp only [v]; omega
        have h3 : 0 ≤ v i := by simp only [v]; positivity
        have h4 : m * v i ≤ 2 * p * (2 * U i) := mul_le_mul hm h2 h3 (by positivity)
        have h5 : (X i : ℤ) + 4 * p * U i ≤ M i := by exact_mod_cast hM i
        linarith
      · have h1 := (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).mpr (hdv i)
        push_cast at h1
        have h2 : ((y i : ℤ) : ZMod p) = Y k i := by
          simp only [y]; push_cast; exact ZMod.natCast_zmod_val _
        rw [h2] at h1
        push_cast
        exact sub_eq_zero.mp h1
    refine covered_of_times (t₁ := u) (t₂ := (u : ℤ) + p) (by omega) ?_
      (key _ (by positivity) (by omega) (by simpa using hu)) (key _ (by positivity) (by omega) ?_)
    · intro h0
      have h1 := congrFun h0 ⟨0, hd⟩
      have := ha ⟨0, hd⟩
      simp only [v, Pi.zero_apply] at h1
      omega
    · intro i
      have h := dvd_add (hu i) (Dvd.intro (v i) rfl : (p : ℤ) ∣ p * v i)
      have e : x i + ((u : ℤ) + p) * v i - y i = x i + u * v i - y i + p * v i := by ring
      rw [e]; exact h

end Alon
