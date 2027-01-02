import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# The maximum force in a static spherical body

Units `G = c = 1`. `m r` is the mass inside radius `r`, `ρ` the energy density, `p` the radial and `q` the
sideways pressure. The structure equations are
`m' = 4 π r² ρ` and `p' = 2 (q - p) / r - (ρ + p) (m + 4 π r³ p) / (r² (1 - 2 m / r))`.
Only right derivatives are asked for, so the matter may consist of layers.
-/

open Set Filter Topology Real

namespace MaxForce

/-- A static spherical body with a regular centre and no horizon, filling `0 < r < R`. -/
structure Body (R : ℝ) (m ρ p q : ℝ → ℝ) : Prop where
  cont_m : ContinuousOn m (Ioo 0 R)
  cont_p : ContinuousOn p (Ioo 0 R)
  mass : ∀ r ∈ Ioo 0 R, HasDerivWithinAt m (4 * π * r ^ 2 * ρ r) (Ici r) r
  balance : ∀ r ∈ Ioo 0 R, HasDerivWithinAt p
    (2 * (q r - p r) / r - (ρ r + p r) * (m r + 4 * π * r ^ 3 * p r) / (r ^ 2 * (1 - 2 * m r / r))) (Ici r) r
  density : ∀ r ∈ Ioo 0 R, 0 ≤ ρ r
  no_horizon : ∀ r ∈ Ioo 0 R, 2 * m r < r
  centre_m : Tendsto (fun r => m r / r) (𝓝[>] 0) (𝓝 0)
  centre_p : Tendsto (fun r => r ^ 2 * p r) (𝓝[>] 0) (𝓝 0)

variable {R : ℝ} {m ρ p q : ℝ → ℝ}

lemma Body.mass_nonneg (h : Body R m ρ p q) {r : ℝ} (hr : r ∈ Ioo 0 R) : 0 ≤ m r := by
  have h0 : Tendsto m (𝓝[>] 0) (𝓝 0) := by
    have : Tendsto (fun r => m r / r * r) (𝓝[>] 0) (𝓝 (0 * 0)) :=
      h.centre_m.mul (tendsto_id.mono_left nhdsWithin_le_nhds)
    simp only [mul_zero] at this
    refine this.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with x hx
    have : x ≠ 0 := ne_of_gt hx
    field_simp
  refine le_of_tendsto h0 ?_
  filter_upwards [Ioo_mem_nhdsGT hr.1] with x hx
  have hsub : ∀ y ∈ Icc x r, y ∈ Ioo 0 R := fun y hy => ⟨hx.1.trans_le hy.1, hy.2.trans_lt hr.2⟩
  have := image_le_of_deriv_right_le_deriv_boundary (f := fun y => -m y)
    (f' := fun y => -(4 * π * y ^ 2 * ρ y)) (B := fun _ => -m x) (B' := fun _ => 0) (a := x) (b := r)
    (h.cont_m.mono hsub).neg
    (fun y hy => (h.mass y (hsub y ⟨hy.1, hy.2.le⟩)).neg) le_rfl
    continuousOn_const (fun y _ => hasDerivWithinAt_const _ _ _)
    (fun y hy => by
      have := h.density y (hsub y ⟨hy.1, hy.2.le⟩)
      have := pi_pos
      have : 0 ≤ 4 * π * y ^ 2 * ρ y := by positivity
      linarith)
    (right_mem_Icc.2 hx.2.le)
  linarith

/-- The quantity that cannot pass its ceiling. -/
noncomputable def charge (a : ℝ) (m p : ℝ → ℝ) (r : ℝ) : ℝ :=
  (4 * π * r ^ 2 * p r + 1 / 2) / √(1 - 2 * m r / r) + a * √(1 - 2 * m r / r)

lemma Body.sqrt_pos (h : Body R m ρ p q) {r : ℝ} (hr : r ∈ Ioo 0 R) : 0 < 1 - 2 * m r / r := by
  have := h.no_horizon r hr
  rw [sub_pos, div_lt_one hr.1]; exact this

lemma Body.charge_tendsto (h : Body R m ρ p q) (a : ℝ) :
    Tendsto (charge a m p) (𝓝[>] 0) (𝓝 (1 / 2 + a)) := by
  have h1 : Tendsto (fun r => 1 - 2 * m r / r) (𝓝[>] 0) (𝓝 1) := by
    have := (h.centre_m.const_mul 2).const_sub 1
    simp only [mul_zero, sub_zero] at this
    exact this.congr fun r => by ring
  have h2 : Tendsto (fun r => √(1 - 2 * m r / r)) (𝓝[>] 0) (𝓝 1) := by
    have := (continuous_sqrt.tendsto 1).comp h1
    rw [Real.sqrt_one] at this
    exact this
  have h3 : Tendsto (fun r => 4 * π * r ^ 2 * p r + 1 / 2) (𝓝[>] 0) (𝓝 (1 / 2)) := by
    have := (h.centre_p.const_mul (4 * π)).add_const (1 / 2)
    simp only [mul_zero, zero_add] at this
    exact this.congr fun r => by ring
  have := (h3.div h2 one_ne_zero).add (h2.const_mul a)
  rw [div_one, mul_one] at this
  exact this

lemma Body.charge_continuous (h : Body R m ρ p q) (a : ℝ) : ContinuousOn (charge a m p) (Ioo 0 R) := by
  have h1 : ContinuousOn (fun r => √(1 - 2 * m r / r)) (Ioo 0 R) :=
    (continuousOn_const.sub ((continuousOn_const.mul h.cont_m).div continuousOn_id
      fun r hr => hr.1.ne')).sqrt
  have h2 : ContinuousOn (fun r => 4 * π * r ^ 2 * p r + 1 / 2) (Ioo 0 R) :=
    (((continuousOn_const.mul (continuousOn_id.pow 2)).mul h.cont_p).add continuousOn_const)
  exact (h2.div h1 fun r hr => (Real.sqrt_pos.2 (h.sqrt_pos hr)).ne').add (continuousOn_const.mul h1)

/-- The law of the charge: `w = m/r`, `P = 4πr²p`, `D = 4πr²ρ`, `Q = 4πr²q`, `f = 1 - 2w`. -/
lemma Body.charge_deriv (h : Body R m ρ p q) (a : ℝ) {r : ℝ} (hr : r ∈ Ioo 0 R) :
    HasDerivWithinAt (charge a m p)
      (((2 * (4 * π * r ^ 2 * q r)) * (1 - 2 * m r / r)
        - (4 * π * r ^ 2 * ρ r + 4 * π * r ^ 2 * p r) * (m r / r + 4 * π * r ^ 2 * p r)
        + (4 * π * r ^ 2 * ρ r - m r / r) * (4 * π * r ^ 2 * p r + 1 / 2 - a * (1 - 2 * m r / r)))
        / (r * (1 - 2 * m r / r) * √(1 - 2 * m r / r))) (Ici r) r := by
  have hr0 : r ≠ 0 := hr.1.ne'
  have hf := h.sqrt_pos hr
  have hid : HasDerivWithinAt (fun x : ℝ => x) 1 (Ici r) r := hasDerivWithinAt_id r _
  have h1 : HasDerivWithinAt (fun x => 1 - 2 * m x / x)
      (-((2 * (4 * π * r ^ 2 * ρ r) * r - 2 * m r * 1) / r ^ 2)) (Ici r) r := by
    have := (((h.mass r hr).const_mul 2).div hid hr0).const_sub 1
    simpa using this
  have h2 := h1.sqrt hf.ne'
  have h3 : HasDerivWithinAt (fun x => 4 * π * x ^ 2 * p x + 1 / 2)
      (4 * π * (2 * r) * p r + 4 * π * r ^ 2 * (2 * (q r - p r) / r
        - (ρ r + p r) * (m r + 4 * π * r ^ 3 * p r) / (r ^ 2 * (1 - 2 * m r / r)))) (Ici r) r := by
    have := ((((hid.pow 2).const_mul (4 * π)).mul (h.balance r hr))).add_const (1 / 2)
    refine this.congr_deriv ?_
    simp
  have hs : 0 < √(1 - 2 * m r / r) := Real.sqrt_pos.2 hf
  have hss : √(1 - 2 * m r / r) ^ 2 = 1 - 2 * m r / r := Real.sq_sqrt hf.le
  have := (h3.div h2 hs.ne').add (h2.const_mul a)
  refine this.congr_deriv ?_
  generalize √(1 - 2 * m r / r) = u at *
  have hm : m r = r * (1 - u ^ 2) / 2 := by rw [hss]; field_simp; ring
  have hu : 1 - 2 * m r / r = u ^ 2 := hss.symm
  rw [hu, hm]
  field_simp
  ring

/-- Barrier: a charge that starts at most at `L` and falls whenever it is above `L` never passes `L`. -/
lemma Body.charge_le (h : Body R m ρ p q) (a L : ℝ) (h0 : 1 / 2 + a ≤ L)
    (hfall : ∀ r ∈ Ioo 0 R, L < charge a m p r →
      (2 * (4 * π * r ^ 2 * q r)) * (1 - 2 * m r / r)
        - (4 * π * r ^ 2 * ρ r + 4 * π * r ^ 2 * p r) * (m r / r + 4 * π * r ^ 2 * p r)
        + (4 * π * r ^ 2 * ρ r - m r / r) * (4 * π * r ^ 2 * p r + 1 / 2 - a * (1 - 2 * m r / r)) < 0)
    {r : ℝ} (hr : r ∈ Ioo 0 R) : charge a m p r ≤ L := by
  refine le_of_forall_pos_le_add fun ε hε => ?_
  have hev : ∀ᶠ x in 𝓝[>] (0 : ℝ), charge a m p x < L + ε :=
    (h.charge_tendsto a).eventually (gt_mem_nhds (by linarith))
  obtain ⟨x, hx, hxr⟩ := (hev.and (Ioo_mem_nhdsGT hr.1)).exists
  have hsub : ∀ y ∈ Icc x r, y ∈ Ioo 0 R := fun y hy => ⟨hxr.1.trans_le hy.1, hy.2.trans_lt hr.2⟩
  refine image_le_of_deriv_right_lt_deriv_boundary (B := fun _ => L + ε) (B' := fun _ => 0)
    ((h.charge_continuous a).mono hsub)
    (fun y hy => h.charge_deriv a (hsub y ⟨hy.1, hy.2.le⟩)) hx.le
    (fun y => hasDerivAt_const _ _) (fun y hy hyL => ?_) (right_mem_Icc.2 hxr.2.le)
  have hy' := hsub y ⟨hy.1, hy.2.le⟩
  have hf := h.sqrt_pos hy'
  refine div_neg_of_neg_of_pos (hfall y hy' (by rw [hyL]; linarith)) ?_
  have := Real.sqrt_pos.2 hf
  have := hy'.1
  positivity

/-- The ceiling of the charge when the sideways pressure is at most `k` times the energy density. -/
theorem Body.charge_bound (h : Body R m ρ p q) {k : ℝ} (hk : 0 ≤ k)
    (hq : ∀ r ∈ Ioo 0 R, q r ≤ k * ρ r) {r : ℝ} (hr : r ∈ Ioo 0 R) :
    charge (2 * k + 1 / 2) m p r ≤ √((k + 1) * (4 * k + 1)) := by
  have hL : 0 ≤ (k + 1) * (4 * k + 1) := by positivity
  refine h.charge_le _ _ (Real.le_sqrt_of_sq_le (by nlinarith)) (fun r hr hC => ?_) hr
  have hf := h.sqrt_pos hr
  have hw : 0 ≤ m r / r := div_nonneg (h.mass_nonneg hr) hr.1.le
  have hπ := pi_pos
  have hD : 0 ≤ 4 * π * r ^ 2 * ρ r := by have := h.density r hr; positivity
  have hQ : 4 * π * r ^ 2 * q r ≤ k * (4 * π * r ^ 2 * ρ r) := by
    have := mul_le_mul_of_nonneg_left (hq r hr) (show 0 ≤ 4 * π * r ^ 2 by positivity)
    linarith
  unfold charge at hC
  have hs := Real.sqrt_pos.2 hf
  have hss := Real.sq_sqrt hf.le
  rw [show 2 * m r / r = 2 * (m r / r) by ring] at *
  generalize 4 * π * r ^ 2 * ρ r = D at *
  generalize 4 * π * r ^ 2 * q r = Q at *
  generalize 4 * π * r ^ 2 * p r = P at *
  generalize m r / r = w at *
  generalize √(1 - 2 * w) = u at *
  have hw2 : w = (1 - u ^ 2) / 2 := by linarith
  -- above the ceiling the square `(w + P)²` beats `2 k w f`
  have key : 2 * k * w * (1 - 2 * w) < (w + P) ^ 2 := by
    by_contra hcon
    push Not at hcon
    set s := (w + P) / u with hsdef
    have hP : w + P = s * u := by rw [hsdef]; field_simp
    have hCs : (P + 1 / 2) / u + (2 * k + 1 / 2) * u = s + (2 * k + 1) * u := by
      have : P = s * u - w := by linarith
      rw [this, hw2]; field_simp; ring
    have hs2 : s ^ 2 ≤ k * (1 - u ^ 2) := by
      have hu2 : 0 < u ^ 2 := by positivity
      have : s ^ 2 * u ^ 2 ≤ k * (1 - u ^ 2) * u ^ 2 := by
        calc s ^ 2 * u ^ 2 = (w + P) ^ 2 := by rw [hP]; ring
          _ ≤ 2 * k * w * (1 - 2 * w) := hcon
          _ = k * (1 - u ^ 2) * u ^ 2 := by rw [hw2]; ring
      exact le_of_mul_le_mul_right this hu2
    rw [hCs] at hC
    have hle : s + (2 * k + 1) * u ≤ √((k + 1) * (4 * k + 1)) := by
      refine Real.le_sqrt_of_sq_le ?_
      rcases hk.eq_or_lt with rfl | hk'
      · have : s = 0 := by nlinarith [sq_nonneg s]
        have : u ^ 2 ≤ 1 := by nlinarith
        subst_vars; nlinarith
      · have h1 : 0 ≤ k * ((k + 1) * (4 * k + 1) - (s + (2 * k + 1) * u) ^ 2) := by
          nlinarith [sq_nonneg (k * u - (2 * k + 1) * s), mul_nonneg hk (sub_nonneg.2 hs2),
            mul_nonneg (sq_nonneg (2 * k + 1)) (sub_nonneg.2 hs2)]
        have := nonneg_of_mul_nonneg_right h1 hk'
        linarith
    linarith
  nlinarith [mul_nonneg (sub_nonneg.2 hQ) hf.le]

/-- **Maximum force theorem.** In a static spherical body with a regular centre, no horizon, `ρ ≥ 0` and
`p_t ≤ k ρ`, the radial force `4πr²p` is at most `k/2` (times `c⁴/G`) at every radius. -/
theorem Body.max_force (h : Body R m ρ p q) {k : ℝ} (hk : 0 ≤ k)
    (hq : ∀ r ∈ Ioo 0 R, q r ≤ k * ρ r) {r : ℝ} (hr : r ∈ Ioo 0 R) :
    4 * π * r ^ 2 * p r ≤ k / 2 := by
  have hC := h.charge_bound hk hq hr
  have hf := h.sqrt_pos hr
  have hs := Real.sqrt_pos.2 hf
  unfold charge at hC
  have hL : √((k + 1) * (4 * k + 1)) ^ 2 = (k + 1) * (4 * k + 1) := Real.sq_sqrt (by positivity)
  generalize √((k + 1) * (4 * k + 1)) = L at *
  generalize √(1 - 2 * m r / r) = u at *
  generalize 4 * π * r ^ 2 * p r = P at *
  have h1 : P + 1 / 2 + (2 * k + 1 / 2) * u ^ 2 ≤ L * u := by
    have := mul_le_mul_of_nonneg_right hC hs.le
    have e : ((P + 1 / 2) / u + (2 * k + 1 / 2) * u) * u = P + 1 / 2 + (2 * k + 1 / 2) * u ^ 2 := by
      field_simp
    linarith
  have h2 : 0 ≤ (4 * k + 1) * (k / 2 - P) := by nlinarith [sq_nonneg (L - (4 * k + 1) * u)]
  have := nonneg_of_mul_nonneg_right h2 (by positivity)
  linarith

/-- With the dominant energy condition only `p_t ≤ ρ` is needed: the force is at most `c⁴ / 2G`. -/
theorem Body.max_force_half (h : Body R m ρ p q) (hq : ∀ r ∈ Ioo 0 R, q r ≤ ρ r) {r : ℝ}
    (hr : r ∈ Ioo 0 R) : 4 * π * r ^ 2 * p r ≤ 1 / 2 :=
  h.max_force zero_le_one (fun r hr => by simpa using hq r hr) hr

/-- The value `c⁴ / 4G` conjectured by Gibbons and Schiller holds when `p_t ≤ ρ / 2`. -/
theorem Body.max_force_quarter (h : Body R m ρ p q) (hq : ∀ r ∈ Ioo 0 R, q r ≤ ρ r / 2) {r : ℝ}
    (hr : r ∈ Ioo 0 R) : 4 * π * r ^ 2 * p r ≤ 1 / 4 := by
  have := h.max_force (k := 1 / 2) (by norm_num) (fun r hr => by linarith [hq r hr]) hr
  linarith

/-- If the trace is not positive, `p + 2 p_t ≤ ρ`, the force is at most `c⁴ / 6G`. -/
theorem Body.max_force_trace (h : Body R m ρ p q) (hq : ∀ r ∈ Ioo 0 R, p r + 2 * q r ≤ ρ r) {r : ℝ}
    (hr : r ∈ Ioo 0 R) : 4 * π * r ^ 2 * p r ≤ 1 / 6 := by
  have hC : charge (3 / 2) m p r ≤ 2 := by
    refine h.charge_le _ _ (by norm_num) (fun r hr hC => ?_) hr
    have hf := h.sqrt_pos hr
    have hw : 0 ≤ m r / r := div_nonneg (h.mass_nonneg hr) hr.1.le
    have hπ := pi_pos
    have hQ : 4 * π * r ^ 2 * p r + 2 * (4 * π * r ^ 2 * q r) ≤ 4 * π * r ^ 2 * ρ r := by
      have := mul_le_mul_of_nonneg_left (hq r hr) (show 0 ≤ 4 * π * r ^ 2 by positivity)
      linarith
    unfold charge at hC
    have hs := Real.sqrt_pos.2 hf
    have hss := Real.sq_sqrt hf.le
    rw [show 2 * m r / r = 2 * (m r / r) by ring] at *
    generalize 4 * π * r ^ 2 * ρ r = D at *
    generalize 4 * π * r ^ 2 * q r = Q at *
    generalize 4 * π * r ^ 2 * p r = P at *
    generalize m r / r = w at *
    generalize √(1 - 2 * w) = u at *
    have hw2 : w = (1 - u ^ 2) / 2 := by linarith
    have hu1 : u ^ 2 ≤ 1 := by linarith
    have hP : 2 * u < P + 1 / 2 + 3 / 2 * u ^ 2 := by
      have := mul_lt_mul_of_pos_right hC hs
      have e : ((P + 1 / 2) / u + 3 / 2 * u) * u = P + 1 / 2 + 3 / 2 * u ^ 2 := by field_simp
      linarith
    have key : w - 3 * w ^ 2 - P - P ^ 2 < 0 := by
      have h1 : 0 < 2 * u - 3 / 2 * u ^ 2 := by nlinarith
      have h2 : (2 * u - 3 / 2 * u ^ 2) ^ 2 < (P + 1 / 2) ^ 2 := by
        apply sq_lt_sq' <;> nlinarith
      have h3 : 0 ≤ u ^ 2 * (1 - u) ^ 2 := by positivity
      rw [hw2]; nlinarith
    nlinarith [mul_nonneg (sub_nonneg.2 hQ) hf.le]
  have hs := Real.sqrt_pos.2 (h.sqrt_pos hr)
  unfold charge at hC
  generalize √(1 - 2 * m r / r) = u at *
  generalize 4 * π * r ^ 2 * p r = P at *
  have := mul_le_mul_of_nonneg_right hC hs.le
  have e : ((P + 1 / 2) / u + 3 / 2 * u) * u = P + 1 / 2 + 3 / 2 * u ^ 2 := by field_simp
  nlinarith [sq_nonneg (3 * u - 2)]

/-- How compact the body can be, wherever the radial pressure is not negative (at the surface it is zero).
No sign is assumed for the pressure deeper inside. -/
theorem Body.compactness (h : Body R m ρ p q) {k : ℝ} (hk : 0 ≤ k)
    (hq : ∀ r ∈ Ioo 0 R, q r ≤ k * ρ r) {r : ℝ} (hr : r ∈ Ioo 0 R) (hp : 0 ≤ p r) :
    (√(k + 1) - √k) ^ 2 ≤ (4 * k + 1) * (1 - 2 * m r / r) := by
  have hC := h.charge_bound hk hq hr
  have hf := h.sqrt_pos hr
  have hs := Real.sqrt_pos.2 hf
  have hss := Real.sq_sqrt hf.le
  have hP : 0 ≤ 4 * π * r ^ 2 * p r := by have := pi_pos; positivity
  unfold charge at hC
  rw [Real.sqrt_mul (by positivity)] at hC
  have ha := Real.sq_sqrt (show 0 ≤ k + 1 by positivity)
  have hb := Real.sq_sqrt hk
  have hc := Real.sq_sqrt (show 0 ≤ 4 * k + 1 by positivity)
  have hb0 := Real.sqrt_nonneg k
  have hab : √k ≤ √(k + 1) := Real.sqrt_le_sqrt (by linarith)
  have hc0 := Real.sqrt_nonneg (4 * k + 1)
  rw [← hss]
  generalize √(1 - 2 * m r / r) = u at *
  generalize 4 * π * r ^ 2 * p r = P at *
  generalize √(k + 1) = a at *
  generalize √k = b at *
  generalize √(4 * k + 1) = c at *
  have h1 : P + 1 / 2 + (2 * k + 1 / 2) * u ^ 2 ≤ a * c * u := by
    have := mul_le_mul_of_nonneg_right hC hs.le
    have e : ((P + 1 / 2) / u + (2 * k + 1 / 2) * u) * u = P + 1 / 2 + (2 * k + 1 / 2) * u ^ 2 := by
      field_simp
    linarith
  have h2 : (c * u - a) ^ 2 ≤ b ^ 2 := by nlinarith
  have h3 : a - b ≤ c * u := by have := abs_le_of_sq_le_sq' h2 hb0; linarith [this.1]
  have h4 : (a - b) ^ 2 ≤ (c * u) ^ 2 := by
    apply sq_le_sq' <;> nlinarith [mul_nonneg hc0 hs.le]
  nlinarith

/-- The assumptions can be met: a ball of constant density held up by sideways pressure alone. -/
theorem body_example : Body (1 / 2) (fun r => r ^ 3) (fun _ => 3 / (4 * π)) (fun _ => 0)
    (fun r => 3 / (4 * π) * r ^ 2 / (2 * (1 - 2 * r ^ 2))) where
  cont_m := by fun_prop
  cont_p := continuousOn_const
  mass r _ := by
    have := (hasDerivAt_pow 3 r).hasDerivWithinAt (s := Ici r)
    refine this.congr_deriv ?_
    have := pi_pos.ne'
    field_simp
    norm_num
    ring
  balance r hr := by
    have h0 : r ≠ 0 := hr.1.ne'
    have h1 : 1 - 2 * r ^ 2 ≠ 0 := by nlinarith [hr.1, hr.2]
    have h2 : 1 - 2 * r ^ 3 / r = 1 - 2 * r ^ 2 := by field_simp
    have hπ := pi_pos.ne'
    refine (hasDerivWithinAt_const r _ (0 : ℝ)).congr_deriv ?_
    rw [h2]
    field_simp
    ring
  density r _ := by have := pi_pos; positivity
  no_horizon r hr := by nlinarith [hr.1, hr.2, mul_pos hr.1 hr.1]
  centre_m := by
    have : Tendsto (fun r : ℝ => r ^ 2) (𝓝[>] 0) (𝓝 (0 ^ 2)) :=
      ((continuous_pow 2).tendsto 0).mono_left nhdsWithin_le_nhds
    rw [zero_pow two_ne_zero] at this
    refine this.congr' ?_
    filter_upwards [self_mem_nhdsWithin] with x hx
    have : x ≠ 0 := ne_of_gt hx
    field_simp
  centre_p := by simp

end MaxForce

#print axioms MaxForce.Body.max_force
#print axioms MaxForce.Body.max_force_half
#print axioms MaxForce.Body.max_force_quarter
#print axioms MaxForce.Body.max_force_trace
#print axioms MaxForce.Body.compactness
#print axioms MaxForce.body_example
