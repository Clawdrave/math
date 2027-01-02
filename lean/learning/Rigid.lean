import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.Field.ZMod
import Mathlib.Data.Fintype.Card
import Mathlib.Algebra.Order.Ring.Nat
import Mathlib.Tactic

/-!
# Rigidity: if nearly every entry of the addition table is explained, the explanation is the true one

`x a + y b = z (a + b)` is asked of most pairs. If rows, columns and symbols with few failures
make up more than two thirds of each class, then on them `x`, `y`, `z` are `l*a+m`, `l*b+n`, `l*s+m+n`.
-/
open Finset
namespace Jump
variable {p : ℕ} [Fact p.Prime]

/-- if the complement is small, something is left -/
lemma pick (S : Finset (ZMod p)) (h : S.card < p) : ∃ b, b ∉ S := by
  by_contra hc
  push Not at hc
  have : S = univ := eq_univ_iff_forall.2 hc
  rw [this, card_univ, ZMod.card] at h
  exact lt_irrefl _ h

lemma card_shift (P : ZMod p → Prop) [DecidablePred P] (d : ZMod p) :
    (univ.filter fun b => P (b + d)).card = (univ.filter P).card := by
  apply card_bij' (fun b _ => b + d) (fun b _ => b - d) <;> simp

/-- an additive self-map of `ZMod p` is multiplication by a constant -/
lemma additive_linear (D : ZMod p → ZMod p) (h : ∀ d e, D (d + e) = D d + D e) (d : ZMod p) :
    D d = D 1 * d := by
  let f : ZMod p →+ ZMod p := AddMonoidHom.mk' D h
  have h1 : f ((d.val) • (1 : ZMod p)) = d.val • f 1 := map_nsmul f _ _
  have h2 : (d.val) • (1 : ZMod p) = d := by simp
  rw [h2, nsmul_eq_mul, ZMod.natCast_zmod_val] at h1
  have h3 : f d = D d := rfl
  have h4 : f 1 = D 1 := rfl
  rw [← h3, h1, h4, mul_comm]

/-- one class of vertices: affine on the good set -/
lemma affine_on (x y z : ZMod p → ZMod p) (G : Finset (ZMod p))
    (hG : 3 * (univ.filter fun a => a ∉ G).card < p)
    (hx : ∀ a ∈ G, 20 * (univ.filter fun b => x a + y b ≠ z (a + b)).card ≤ p) :
    ∃ l m, ∀ a ∈ G, x a = l * a + m := by
  have hp : 0 < p := (Fact.out : p.Prime).pos
  have key : ∀ a ∈ G, ∀ a' ∈ G, ∀ d, a + d ∈ G → a' + d ∈ G → x (a + d) - x a = x (a' + d) - x a' := by
    intro a ha a' ha' d had had'
    have e1 := hx _ had
    have e2 := hx _ ha
    have e3 := hx _ had'
    have e4 := hx _ ha'
    have s2 := card_shift (fun b => x a + y b ≠ z (a + b)) d
    have s4 := card_shift (fun b => x a' + y b ≠ z (a' + b)) d
    obtain ⟨b, hb⟩ := pick ((univ.filter fun b => x (a + d) + y b ≠ z (a + d + b)) ∪
      (univ.filter fun b => x a + y (b + d) ≠ z (a + (b + d))) ∪
      (univ.filter fun b => x (a' + d) + y b ≠ z (a' + d + b)) ∪
      (univ.filter fun b => x a' + y (b + d) ≠ z (a' + (b + d)))) (by
        refine lt_of_le_of_lt ((card_union_le _ _).trans (Nat.add_le_add_right
          ((card_union_le _ _).trans (Nat.add_le_add_right (card_union_le _ _) _)) _)) ?_
        omega)
    simp only [mem_union, mem_filter, mem_univ, true_and, not_or, not_not] at hb
    obtain ⟨⟨⟨h1, h2⟩, h3⟩, h4⟩ := hb
    have r1 : a + (b + d) = a + d + b := by ring
    have r2 : a' + (b + d) = a' + d + b := by ring
    rw [r1] at h2
    rw [r2] at h4
    linear_combination h1 - h2 - h3 + h4
  have two : ∀ d, ∃ a, a ∈ G ∧ a + d ∈ G := by
    intro d
    have s := card_shift (fun a => a ∉ G) d
    obtain ⟨a, ha⟩ := pick ((univ.filter fun a => a ∉ G) ∪ (univ.filter fun a => a + d ∉ G)) (by
      refine lt_of_le_of_lt (card_union_le _ _) ?_; omega)
    simp only [mem_union, mem_filter, mem_univ, true_and, not_or, not_not] at ha
    exact ⟨a, ha⟩
  choose c hc hcd using two
  let D : ZMod p → ZMod p := fun d => x (c d + d) - x (c d)
  have hD : ∀ a ∈ G, ∀ d, a + d ∈ G → x (a + d) - x a = D d := fun a ha d had =>
    key a ha (c d) (hc d) d had (hcd d)
  have add : ∀ d e, D (d + e) = D d + D e := by
    intro d e
    have s1 := card_shift (fun a => a ∉ G) d
    have s2 := card_shift (fun a => a ∉ G) (d + e)
    obtain ⟨a, ha⟩ := pick ((univ.filter fun a => a ∉ G) ∪ (univ.filter fun a => a + d ∉ G) ∪
        (univ.filter fun a => a + (d + e) ∉ G)) (by
      refine lt_of_le_of_lt ((card_union_le _ _).trans (Nat.add_le_add_right (card_union_le _ _) _)) ?_
      omega)
    simp only [mem_union, mem_filter, mem_univ, true_and, not_or, not_not] at ha
    obtain ⟨⟨h1, h2⟩, h3⟩ := ha
    have q1 := hD a h1 d h2
    have q2 := hD a h1 (d + e) h3
    have q3 := hD (a + d) h2 e (by rw [add_assoc]; exact h3)
    rw [add_assoc] at q3
    linear_combination q1 + q3 - q2
  refine ⟨D 1, x (c 0) - D 1 * c 0, fun a ha => ?_⟩
  have q := hD (c 0) (hc 0) (a - c 0) (by simpa using ha)
  rw [additive_linear D add (a - c 0)] at q
  have r : c 0 + (a - c 0) = a := by ring
  rw [r] at q
  linear_combination q

/-- **Rigidity lemma.** -/
theorem rigid (x y z : ZMod p → ZMod p) (R C S : Finset (ZMod p))
    (hR : 3 * (univ.filter fun a => a ∉ R).card < p) (hC : 3 * (univ.filter fun b => b ∉ C).card < p)
    (hx : ∀ a ∈ R, 20 * (univ.filter fun b => x a + y b ≠ z (a + b)).card ≤ p)
    (hy : ∀ b ∈ C, 20 * (univ.filter fun a => x a + y b ≠ z (a + b)).card ≤ p)
    (hz : ∀ s ∈ S, 20 * (univ.filter fun a => x a + y (s - a) ≠ z s).card ≤ p) :
    ∃ l m n, (∀ a ∈ R, x a = l * a + m) ∧ (∀ b ∈ C, y b = l * b + n) ∧ ∀ s ∈ S, z s = l * s + m + n := by
  obtain ⟨l, m, hl⟩ := affine_on x y z R hR hx
  obtain ⟨k, n, hk⟩ := affine_on y x z C hC (by
    intro b hb
    have := hy b hb
    have e : (univ.filter fun a => y b + x a ≠ z (b + a)) = univ.filter fun a => x a + y b ≠ z (a + b) := by
      ext a; simp [add_comm]
    rw [e]; exact this)
  -- the two slopes agree
  have sl : k = l := by
    have s1 := card_shift (fun a => a ∉ R) 1
    obtain ⟨a, ha⟩ := pick ((univ.filter fun a => a ∉ R) ∪ (univ.filter fun a => a + 1 ∉ R)) (by
      refine lt_of_le_of_lt (card_union_le _ _) ?_; omega)
    simp only [mem_union, mem_filter, mem_univ, true_and, not_or, not_not] at ha
    obtain ⟨a1, a2⟩ := ha
    have s2 := card_shift (fun b => b ∉ C) 1
    have s3 := card_shift (fun b => x a + y b ≠ z (a + b)) 1
    have e1 := hx _ a1
    have e2 := hx _ a2
    obtain ⟨b, hb⟩ := pick ((univ.filter fun b => b ∉ C) ∪ (univ.filter fun b => b + 1 ∉ C) ∪
        (univ.filter fun b => x (a + 1) + y b ≠ z (a + 1 + b)) ∪
        (univ.filter fun b => x a + y (b + 1) ≠ z (a + (b + 1)))) (by
      refine lt_of_le_of_lt ((card_union_le _ _).trans (Nat.add_le_add_right
          ((card_union_le _ _).trans (Nat.add_le_add_right (card_union_le _ _) _)) _)) ?_
      omega)
    simp only [mem_union, mem_filter, mem_univ, true_and, not_or, not_not] at hb
    obtain ⟨⟨⟨b1, b2⟩, h1⟩, h2⟩ := hb
    have r : a + (b + 1) = a + 1 + b := by ring
    rw [r] at h2
    rw [hl _ a2, hk _ b1] at h1
    rw [hl _ a1, hk _ b2] at h2
    linear_combination h2 - h1
  subst sl
  refine ⟨k, m, n, hl, hk, fun s hs => ?_⟩
  have e := hz s hs
  have sh : (univ.filter fun a => s - a ∉ C).card = (univ.filter fun b => b ∉ C).card := by
    apply card_bij' (fun a _ => s - a) (fun b _ => s - b) <;> simp
  obtain ⟨a, ha⟩ := pick ((univ.filter fun a => a ∉ R) ∪ (univ.filter fun a => s - a ∉ C) ∪
      (univ.filter fun a => x a + y (s - a) ≠ z s)) (by
    refine lt_of_le_of_lt ((card_union_le _ _).trans (Nat.add_le_add_right (card_union_le _ _) _)) ?_
    omega)
  simp only [mem_union, mem_filter, mem_univ, true_and, not_or, not_not] at ha
  obtain ⟨⟨a1, a2⟩, h⟩ := ha
  rw [hl _ a1, hk _ a2] at h
  linear_combination -h

end Jump
#print axioms Jump.rigid
