import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Data.Nat.Prime.Factorial
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Prod
import Mathlib.Algebra.BigOperators.Associated
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.IntervalCases

open Finset

/-- An `n × n` multiplicative magic square: different positive whole numbers, and every row,
column and both diagonals have the same product. -/
structure Magic (n : ℕ) (f : Fin n → Fin n → ℕ) : Prop where
  pos : ∀ i j, 0 < f i j
  different : ∀ i j i' j', f i j = f i' j' → i = i' ∧ j = j'
  lines : ∃ P, (∀ i, ∏ j, f i j = P) ∧ (∀ j, ∏ i, f i j = P) ∧
    ∏ i, f i i = P ∧ ∏ i, f i (Fin.rev i) = P

/-- How many times `p` divides `x`, for `0 < x < 2 ^ 11`, in a form that computes. -/
def pval (p x : ℕ) : ℕ := ((List.range 10).filter fun i => x % p ^ (i + 1) = 0).length

theorem pval_eq {p x : ℕ} (hp : p.Prime) (h0 : x ≠ 0) (hx : x < 2 ^ 11) :
    pval p x = x.factorization p := by
  have hle : x.factorization p ≤ 10 := by
    by_contra h
    push Not at h
    have h1 : p ^ x.factorization p ≤ x := Nat.le_of_dvd (Nat.pos_of_ne_zero h0) (Nat.ordProj_dvd x p)
    have h2 : 2 ^ 11 ≤ p ^ x.factorization p :=
      (Nat.pow_le_pow_left hp.two_le 11).trans (Nat.pow_le_pow_right hp.pos h)
    omega
  have h1 : ∀ i, (x % p ^ (i + 1) = 0) ↔ i < x.factorization p := by
    intro i
    rw [← Nat.dvd_iff_mod_eq_zero, hp.pow_dvd_iff_le_factorization h0]; omega
  unfold pval
  simp only [h1]
  generalize x.factorization p = k at hle
  interval_cases k <;> rfl

/-- The numbers up to `m` whose prime factors are all at most `m / n`. -/
def usable (n m : ℕ) : Finset ℕ := (Icc 1 m).filter fun x => ((m / n).factorial ^ 10) % x = 0

/-- The score of `x`: how often each listed prime divides it, times that prime's weight. -/
def score (c : List (ℕ × ℕ)) (x : ℕ) : ℕ := (c.map fun q => q.2 * pval q.1 x).sum

/-- What the numbers left out must score at least. -/
def need (n m : ℕ) (c : List (ℕ × ℕ)) : ℕ :=
  (c.map fun q => q.2 * ((∑ x ∈ usable n m, pval q.1 x) % n)).sum

/-- The certificate: the numbers left out cannot score that much. -/
def Cert (n m t : ℕ) (c : List (ℕ × ℕ)) : Prop :=
  m < 2 ^ 11 ∧ (∀ q ∈ c, q.1.Prime) ∧
    ((usable n m).card - n * n) * t + ∑ x ∈ usable n m, (score c x - t) < need n m c

theorem sum_score (c : List (ℕ × ℕ)) (K : Finset ℕ) :
    ∑ x ∈ K, score c x = (c.map fun q => q.2 * ∑ x ∈ K, pval q.1 x).sum := by
  induction c with
  | nil => simp [score]
  | cons q c ih =>
    have : ∀ x, score (q :: c) x = q.2 * pval q.1 x + score c x := by intro x; simp [score]
    simp only [this, sum_add_distrib, ih, List.map_cons, List.sum_cons, mul_sum]

/-- Only the rows are needed. -/
theorem rows_bound (n m t : ℕ) (c : List (ℕ × ℕ)) (hn : 0 < n) (hc : Cert n m t c)
    (f : Fin n → Fin n → ℕ) (hpos : ∀ i j, 0 < f i j)
    (hinj : ∀ i j i' j', f i j = f i' j' → i = i' ∧ j = j')
    (P : ℕ) (hrow : ∀ i, ∏ j, f i j = P) : ∃ i j, m < f i j := by
  classical
  by_contra hno
  push Not at hno
  obtain ⟨hm, hprime, hcert⟩ := hc
  have hinj' : Function.Injective fun q : Fin n × Fin n => f q.1 q.2 := by
    rintro ⟨i, j⟩ ⟨i', j'⟩ h
    obtain ⟨h1, h2⟩ := hinj i j i' j' h
    rw [h1, h2]
  let S : Finset ℕ := univ.image fun q : Fin n × Fin n => f q.1 q.2
  have hScard : S.card = n * n := by
    rw [card_image_of_injective _ hinj']; simp
  have hSmem : ∀ x ∈ S, ∃ i j, f i j = x := by
    intro x hx
    obtain ⟨⟨i, j⟩, _, h⟩ := mem_image.1 hx
    exact ⟨i, j, h⟩
  -- a prime that is used has a multiple in every row
  have hsmall : ∀ x ∈ S, ∀ p, p.Prime → p ∣ x → p ≤ m / n := by
    intro x hx p hp hpx
    obtain ⟨i, j, rfl⟩ := hSmem x hx
    have hP : p ∣ P := by rw [← hrow i]; exact hpx.trans (dvd_prod_of_mem _ (mem_univ j))
    have hall : ∀ i, ∃ j, p ∣ f i j := by
      intro i
      rw [← hrow i] at hP
      obtain ⟨j, _, hj⟩ := (hp.prime.dvd_finsetProd_iff _).1 hP
      exact ⟨j, hj⟩
    choose g hg using hall
    have hcard : (univ.image fun i => f i (g i) / p).card = n := by
      rw [card_image_of_injective]
      · simp
      · intro a b hab
        have h1 : f a (g a) = f b (g b) := by
          rw [← Nat.div_mul_cancel (hg a), ← Nat.div_mul_cancel (hg b)]
          exact congrArg (· * p) hab
        exact (hinj _ _ _ _ h1).1
    have hsub : (univ.image fun i => f i (g i) / p) ⊆ Icc 1 (m / p) := by
      intro y hy
      obtain ⟨a, _, rfl⟩ := mem_image.1 hy
      rw [mem_Icc]
      exact ⟨Nat.div_pos (Nat.le_of_dvd (hpos _ _) (hg a)) hp.pos, Nat.div_le_div_right (hno _ _)⟩
    have h1 := card_le_card hsub
    rw [hcard, Nat.card_Icc, Nat.add_sub_cancel] at h1
    rw [Nat.le_div_iff_mul_le hn]
    rw [Nat.le_div_iff_mul_le hp.pos] at h1
    linarith [mul_comm n p]
  have hSU : S ⊆ usable n m := by
    intro x hx
    obtain ⟨i, j, hij⟩ := hSmem x hx
    have hx0 : 0 < x := by rw [← hij]; exact hpos i j
    have hxm : x ≤ m := by rw [← hij]; exact hno i j
    rw [usable, mem_filter, mem_Icc]
    refine ⟨⟨hx0, hxm⟩, ?_⟩
    rw [← Nat.dvd_iff_mod_eq_zero]
    rw [← Nat.factorization_le_iff_dvd hx0.ne' (pow_ne_zero _ (Nat.factorial_ne_zero _))]
    intro p
    by_cases h : p.Prime ∧ p ∣ x
    · have h1 := hsmall x hx p h.1 h.2
      have h2 : 1 ≤ ((m / n).factorial).factorization p :=
        (h.1.dvd_iff_one_le_factorization (Nat.factorial_ne_zero _)).1 ((h.1.dvd_factorial).2 h1)
      have h3 : x.factorization p ≤ 10 := by
        rw [← pval_eq h.1 hx0.ne' (by omega)]
        exact (List.length_filter_le _ _).trans (by simp)
      rw [Nat.factorization_pow]
      simp only [smul_apply, smul_eq_mul]
      omega
    · have : x.factorization p = 0 := by
        rw [Nat.factorization_eq_zero_iff]; tauto
      rw [this]; exact Nat.zero_le _
  -- each prime's total over the square is a multiple of `n`
  have hdiv : ∀ p, p.Prime → n ∣ ∑ x ∈ S, pval p x := by
    intro p hp
    have h1 : ∑ x ∈ S, pval p x = ∑ i : Fin n, ∑ j : Fin n, pval p (f i j) := by
      rw [sum_image (fun a _ b _ h => hinj' h), ← univ_product_univ, sum_product]
    have h2 : ∀ i, ∑ j : Fin n, pval p (f i j) = P.factorization p := by
      intro i
      rw [← hrow i, Nat.factorization_prod (fun j _ => (hpos i j).ne'), sum_apply]
      refine sum_congr rfl fun j _ => pval_eq hp (hpos i j).ne' ?_
      have := hno i j; omega
    rw [h1, sum_congr rfl fun i _ => h2 i]
    simp
  -- so the numbers left out carry at least the remainder
  obtain ⟨K, hK⟩ : ∃ K, K = usable n m \ S := ⟨_, rfl⟩
  have hKcard : K.card = (usable n m).card - n * n := by
    rw [hK, card_sdiff_of_subset hSU, hScard]
  have hKsub : K ⊆ usable n m := by rw [hK]; exact sdiff_subset
  have hrem : ∀ p, p.Prime → (∑ x ∈ usable n m, pval p x) % n ≤ ∑ x ∈ K, pval p x := by
    intro p hp
    have h1 : ∑ x ∈ K, pval p x + ∑ x ∈ S, pval p x = ∑ x ∈ usable n m, pval p x := by
      rw [hK]; exact sum_sdiff hSU
    obtain ⟨d, hd⟩ := hdiv p hp
    rw [← h1, hd, Nat.add_mul_mod_self_left]
    exact Nat.mod_le _ _
  have hneed : need n m c ≤ ∑ x ∈ K, score c x := by
    rw [sum_score, need]
    exact List.sum_le_sum fun q hq => Nat.mul_le_mul_left _ (hrem q.1 (hprime q hq))
  have hcan : ∑ x ∈ K, score c x ≤ K.card * t + ∑ x ∈ usable n m, (score c x - t) := by
    calc ∑ x ∈ K, score c x ≤ ∑ x ∈ K, (t + (score c x - t)) := sum_le_sum fun x _ => by omega
      _ = K.card * t + ∑ x ∈ K, (score c x - t) := by rw [sum_add_distrib]; simp
      _ ≤ _ := Nat.add_le_add_left (sum_le_sum_of_subset hKsub) _
  rw [hKcard] at hcan
  omega

/-- No multiplicative magic square stays at or below `m`. -/
theorem no_lower (n m t : ℕ) (c : List (ℕ × ℕ)) (hn : 0 < n) (hc : Cert n m t c)
    (f : Fin n → Fin n → ℕ) (hf : Magic n f) : ∃ i j, m < f i j := by
  obtain ⟨P, h, _⟩ := hf.lines
  exact rows_bound n m t c hn hc f hf.pos hf.different P h

instance (n m t : ℕ) (c : List (ℕ × ℕ)) : Decidable (Cert n m t c) := by
  unfold Cert; infer_instance

/-- `M` is the smallest possible largest number: some square stays at or below `M`, and every
square has a number that is at least `M`. -/
def Limit (n M : ℕ) : Prop :=
  (∃ f, Magic n f ∧ ∀ i j, f i j ≤ M) ∧ ∀ f, Magic n f → ∃ i j, M ≤ f i j

/-- No 8 × 8 square stays below 117. -/
theorem lower_8 (f : Fin 8 → Fin 8 → ℕ) (hf : Magic 8 f) : ∃ i j, 117 ≤ f i j :=
  no_lower 8 116 3 [(3, 1), (7, 1), (11, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 9 × 9 square stays below 153. -/
theorem lower_9 (f : Fin 9 → Fin 9 → ℕ) (hf : Magic 9 f) : ∃ i j, 153 ≤ f i j :=
  no_lower 9 152 10 [(2, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 10 × 10 square stays below 190. -/
theorem lower_10 (f : Fin 10 → Fin 10 → ℕ) (hf : Magic 10 f) : ∃ i j, 190 ≤ f i j :=
  no_lower 10 189 1 [(11, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 11 × 11 square stays below 231. -/
theorem lower_11 (f : Fin 11 → Fin 11 → ℕ) (hf : Magic 11 f) : ∃ i j, 231 ≤ f i j :=
  no_lower 11 230 1 [(11, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 12 × 12 square stays below 276. -/
theorem lower_12 (f : Fin 12 → Fin 12 → ℕ) (hf : Magic 12 f) : ∃ i j, 276 ≤ f i j :=
  no_lower 12 275 1 [(13, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 13 × 13 square stays below 350. -/
theorem lower_13 (f : Fin 13 → Fin 13 → ℕ) (hf : Magic 13 f) : ∃ i j, 350 ≤ f i j :=
  no_lower 13 349 3 [(5, 1), (7, 1), (11, 1), (17, 2), (19, 2), (23, 2)] (by norm_num) (by decide +kernel) f hf

/-- No 14 × 14 square stays below 406. -/
theorem lower_14 (f : Fin 14 → Fin 14 → ℕ) (hf : Magic 14 f) : ∃ i j, 406 ≤ f i j :=
  no_lower 14 405 1 [(17, 1), (19, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 15 × 15 square stays below 465. -/
theorem lower_15 (f : Fin 15 → Fin 15 → ℕ) (hf : Magic 15 f) : ∃ i j, 465 ≤ f i j :=
  no_lower 15 464 1 [(17, 1), (19, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 16 × 16 square stays below 540. -/
theorem lower_16 (f : Fin 16 → Fin 16 → ℕ) (hf : Magic 16 f) : ∃ i j, 540 ≤ f i j :=
  no_lower 16 539 6 [(3, 1), (5, 2), (7, 2), (11, 2), (13, 3), (19, 4), (23, 4), (29, 3), (31, 3)] (by norm_num) (by decide +kernel) f hf

/-- No 17 × 17 square stays below 627. -/
theorem lower_17 (f : Fin 17 → Fin 17 → ℕ) (hf : Magic 17 f) : ∃ i j, 627 ≤ f i j :=
  no_lower 17 626 1 [(13, 1), (19, 1), (23, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 18 × 18 square stays below 702. -/
theorem lower_18 (f : Fin 18 → Fin 18 → ℕ) (hf : Magic 18 f) : ∃ i j, 702 ≤ f i j :=
  no_lower 18 701 11 [(2, 1), (3, 2), (5, 3), (7, 3), (11, 4), (13, 5), (17, 5), (19, 3), (23, 6), (29, 6), (31, 6)] (by norm_num) (by decide +kernel) f hf

/-- No 19 × 19 square stays below 779. -/
theorem lower_19 (f : Fin 19 → Fin 19 → ℕ) (hf : Magic 19 f) : ∃ i j, 779 ≤ f i j :=
  no_lower 19 778 2 [(11, 1), (23, 2), (29, 2), (31, 2)] (by norm_num) (by decide +kernel) f hf

/-- No 20 × 20 square stays below 860. -/
theorem lower_20 (f : Fin 20 → Fin 20 → ℕ) (hf : Magic 20 f) : ∃ i j, 860 ≤ f i j :=
  no_lower 20 859 2 [(7, 1), (11, 1), (23, 2), (29, 1), (31, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 21 × 21 square stays below 943. -/
theorem lower_21 (f : Fin 21 → Fin 21 → ℕ) (hf : Magic 21 f) : ∃ i j, 943 ≤ f i j :=
  no_lower 21 942 1 [(17, 1), (23, 1), (29, 1), (31, 1), (37, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 22 × 22 square stays below 1034. -/
theorem lower_22 (f : Fin 22 → Fin 22 → ℕ) (hf : Magic 22 f) : ∃ i j, 1034 ≤ f i j :=
  no_lower 22 1033 1 [(17, 1), (29, 1), (31, 1), (37, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 23 × 23 square stays below 1173. -/
theorem lower_23 (f : Fin 23 → Fin 23 → ℕ) (hf : Magic 23 f) : ∃ i j, 1173 ≤ f i j :=
  no_lower 23 1172 3 [(7, 1), (11, 1), (13, 1), (17, 2), (19, 2), (29, 2), (31, 2), (37, 2), (41, 2)] (by norm_num) (by decide +kernel) f hf

/-- No 24 × 24 square stays below 1272. -/
theorem lower_24 (f : Fin 24 → Fin 24 → ℕ) (hf : Magic 24 f) : ∃ i j, 1272 ≤ f i j :=
  no_lower 24 1271 1 [(19, 1), (29, 1), (31, 1), (37, 1)] (by norm_num) (by decide +kernel) f hf

/-- No 25 × 25 square stays below 1421. -/
theorem lower_25 (f : Fin 25 → Fin 25 → ℕ) (hf : Magic 25 f) : ∃ i j, 1421 ≤ f i j :=
  no_lower 25 1420 1 [(19, 1), (29, 1), (31, 1), (37, 1), (41, 1), (43, 1), (47, 1)] (by norm_num) (by decide +kernel) f hf
