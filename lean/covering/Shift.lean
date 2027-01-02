import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic

open Finset

namespace Alon

variable {d p : ℕ} [hp : Fact p.Prime]

theorem cs {ι : Type*} (s : Finset ι) (f : ι → ℕ) : (∑ i ∈ s, f i) ^ 2 ≤ s.card * ∑ i ∈ s, f i ^ 2 := by
  have h := sum_mul_sq_le_sq_mul_sq s (fun _ => (1 : ℤ)) fun i => (f i : ℤ)
  simp only [one_mul, one_pow, sum_const, nsmul_eq_mul, mul_one] at h
  exact_mod_cast h

/-- `z` is bad for `H` when no multiple of `z` is a sum of two elements of `H`. -/
def Bad (H : Finset (Fin d → ZMod p)) (z : Fin d → ZMod p) : Prop :=
  ∀ h ∈ H, ∀ h' ∈ H, ∀ s : ZMod p, h + h' ≠ s • z

/-- How many ways `a` can be written as `h + s z` with `h ∈ H`. -/
def R (H : Finset (Fin d → ZMod p)) (z a : Fin d → ZMod p) : ℕ :=
  ∑ u ∈ H ×ˢ (univ : Finset (ZMod p)), if u.1 + u.2 • z = a then 1 else 0

theorem card_G : Fintype.card (Fin d → ZMod p) = p ^ d := by simp [ZMod.card]

theorem sum_R (H : Finset (Fin d → ZMod p)) (z : Fin d → ZMod p) :
    ∑ a, R H z a = H.card * p := by
  unfold R
  rw [sum_comm]
  simp [ZMod.card]

theorem sum_R_neg (H : Finset (Fin d → ZMod p)) (z : Fin d → ZMod p) :
    ∑ a, R H z (-a) = H.card * p := by
  rw [← sum_R H z]
  exact Fintype.sum_equiv (Equiv.neg _) _ _ fun _ => rfl

theorem sum_R_neg_sq (H : Finset (Fin d → ZMod p)) (z : Fin d → ZMod p) :
    ∑ a, R H z (-a) ^ 2 = ∑ a, R H z a ^ 2 :=
  Fintype.sum_equiv (Equiv.neg _) _ _ fun _ => rfl

/-- Cauchy–Schwarz for every `z`. -/
theorem all_z (H : Finset (Fin d → ZMod p)) (z : Fin d → ZMod p) :
    (H.card * p) ^ 2 ≤ p ^ d * ∑ a, R H z a ^ 2 := by
  have h := cs (univ : Finset (Fin d → ZMod p)) fun a => R H z a
  rwa [sum_R, card_univ, card_G] at h

/-- Cauchy–Schwarz gains a factor `2` when `z` is bad. -/
theorem bad_z (H : Finset (Fin d → ZMod p)) (z : Fin d → ZMod p) (hz : Bad H z) :
    2 * (H.card * p) ^ 2 ≤ p ^ d * ∑ a, R H z a ^ 2 := by
  have h0 : ∀ a, R H z a * R H z (-a) = 0 := by
    intro a
    by_contra hne
    have h1 : R H z a ≠ 0 := left_ne_zero_of_mul hne
    have h2 : R H z (-a) ≠ 0 := right_ne_zero_of_mul hne
    unfold R at h1 h2
    obtain ⟨u, hu, hu'⟩ := exists_ne_zero_of_sum_ne_zero h1
    obtain ⟨w, hw, hw'⟩ := exists_ne_zero_of_sum_ne_zero h2
    have hu1 : u.1 + u.2 • z = a := by by_contra h; simp [h] at hu'
    have hw1 : w.1 + w.2 • z = -a := by by_contra h; simp [h] at hw'
    refine hz u.1 (mem_product.mp hu).1 w.1 (mem_product.mp hw).1 (-(u.2 + w.2)) ?_
    have : u.1 + u.2 • z + (w.1 + w.2 • z) = 0 := by rw [hu1, hw1]; simp
    rw [neg_smul, add_smul]
    have h3 : u.1 + w.1 + (u.2 • z + w.2 • z) = 0 := by rw [← this]; abel
    exact eq_neg_of_add_eq_zero_left h3
  have h := cs (s := (univ : Finset (Fin d → ZMod p)))
    (f := fun a => R H z a + R H z (-a))
  have e : ∑ a, (R H z a + R H z (-a)) ^ 2 = 2 * ∑ a, R H z a ^ 2 := by
    have : ∀ a, (R H z a + R H z (-a)) ^ 2 = R H z a ^ 2 + R H z (-a) ^ 2 := fun a => by
      have := h0 a; ring_nf; ring_nf at this; rw [this]; ring
    simp_rw [this]
    rw [sum_add_distrib, sum_R_neg_sq]; ring
  rw [e, sum_add_distrib, sum_R, sum_R_neg, card_univ, card_G] at h
  nlinarith

/-- Summed over all `z`, collisions are rare. -/
theorem sum_z (H : Finset (Fin d → ZMod p)) :
    ∑ z, ∑ a, R H z a ^ 2 ≤ H.card * p * (H.card * (p - 1) + p ^ d) := by
  classical
  have e : ∀ z, ∑ a, R H z a ^ 2 = ∑ u ∈ H ×ˢ (univ : Finset (ZMod p)),
      ∑ w ∈ H ×ˢ (univ : Finset (ZMod p)), if u.1 + u.2 • z = w.1 + w.2 • z then 1 else 0 := by
    intro z
    unfold R
    simp_rw [sq, sum_mul_sum]
    rw [sum_comm]
    refine sum_congr rfl fun u _ => ?_
    rw [sum_comm]
    refine sum_congr rfl fun w _ => ?_
    simp [eq_comm]
  simp_rw [e]
  rw [sum_comm]
  have hc : H.card * p = (H ×ˢ (univ : Finset (ZMod p))).card := by simp [ZMod.card]
  rw [hc, ← smul_eq_mul]
  refine sum_le_card_nsmul _ _ _ fun u _ => ?_
  rw [sum_comm]
  have hb : ∀ w ∈ H ×ˢ (univ : Finset (ZMod p)),
      (∑ z : Fin d → ZMod p, if u.1 + u.2 • z = w.1 + w.2 • z then 1 else 0)
      ≤ (if w.2 ≠ u.2 then 1 else 0) + (if w = u then p ^ d else 0) := by
    intro w _
    rw [← card_filter]
    by_cases hs : w.2 = u.2
    · by_cases hw : w = u
      · simp only [hw, ne_eq, not_true_eq_false, ite_false, ite_true, zero_add]
        exact (card_filter_le _ _).trans (by rw [card_univ, card_G])
      · have : w.1 ≠ u.1 := fun h => hw (Prod.ext h hs)
        simp only [hs, add_left_inj, ne_eq, not_true_eq_false, ite_false, hw, zero_add,
          Nat.le_zero, card_eq_zero]
        exact filter_eq_empty_iff.mpr fun _ _ h => this h.symm
    · simp only [ne_eq, hs, not_false_eq_true, ite_true]
      refine le_trans (card_le_one.mpr fun z hz z' hz' => ?_) (Nat.le_add_right _ _)
      simp only [mem_filter, mem_univ, true_and] at hz hz'
      have h1 : (u.2 - w.2) • (z - z') = 0 := by
        have e1 : u.2 • z - w.2 • z = w.1 - u.1 := by
          rw [sub_eq_sub_iff_add_eq_add, add_comm, hz, add_comm]
        have e2 : u.2 • z' - w.2 • z' = w.1 - u.1 := by
          rw [sub_eq_sub_iff_add_eq_add, add_comm, hz', add_comm]
        rw [smul_sub, sub_smul, sub_smul, e1, e2, sub_self]
      rcases smul_eq_zero.mp h1 with h | h
      · exact absurd (sub_eq_zero.mp h).symm hs
      · exact sub_eq_zero.mp h
  refine (sum_le_sum hb).trans ?_
  rw [sum_add_distrib]
  refine Nat.add_le_add ?_ ?_
  · rw [sum_product]
    simp only [← card_filter]
    rw [sum_const, smul_eq_mul]
    refine Nat.mul_le_mul_left _ ?_
    rw [filter_ne', card_erase_of_mem (mem_univ _), card_univ, ZMod.card]
  · rw [sum_ite_eq']
    split_ifs <;> simp

/-- Few `z` are bad. This replaces the flatness theorem. -/
theorem card_bad (H : Finset (Fin d → ZMod p)) [DecidablePred (Bad H)] :
    (univ.filter (Bad H)).card * (H.card * p) ≤ (p ^ d) ^ 2 := by
  rcases Nat.eq_zero_or_pos H.card with h0 | h0
  · simp [h0]
  have hp1 : 1 ≤ p := hp.out.one_lt.le
  have h1 : ∑ z : Fin d → ZMod p, ((H.card * p) ^ 2 + if Bad H z then (H.card * p) ^ 2 else 0)
      ≤ ∑ z : Fin d → ZMod p, p ^ d * ∑ a, R H z a ^ 2 := by
    refine sum_le_sum fun z _ => ?_
    split_ifs with hz
    · have := bad_z H z hz; linarith
    · simpa using all_z H z
  rw [sum_add_distrib, ← mul_sum, ← sum_filter, sum_const, sum_const, card_univ, card_G] at h1
  simp only [smul_eq_mul] at h1
  have h2 := h1.trans (Nat.mul_le_mul_left (p ^ d) (sum_z H))
  set B := (univ.filter (Bad H)).card
  set h := H.card
  set q := p ^ d
  obtain ⟨r, rfl⟩ : ∃ r, p = r + 1 := ⟨p - 1, by omega⟩
  simp only [Nat.add_sub_cancel] at h2
  have h3 : (h * (r + 1)) * (B * (h * (r + 1))) ≤ (h * (r + 1)) * q ^ 2 := by nlinarith
  exact Nat.le_of_mul_le_mul_left h3 (by positivity)

end Alon
