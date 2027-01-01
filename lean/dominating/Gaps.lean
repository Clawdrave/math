import Main
import Mathlib.NumberTheory.Bertrand

/-- There is a prime in `(x, r x]`. -/
def Gap (r x : ℝ) : Prop := ∃ p : ℕ, p.Prime ∧ x < p ∧ (p : ℝ) ≤ r * x

theorem link {r : ℝ} (hr : 0 ≤ r) (q : ℕ) (hq : q.Prime) (p : ℝ) (h : (q : ℝ) ≤ r * p)
    (ih : ∀ x : ℝ, (q : ℝ) ≤ x → Gap r x) : ∀ x : ℝ, p ≤ x → Gap r x := by
  intro x hx
  rcases lt_or_ge x (q : ℝ) with h1 | h1
  · exact ⟨q, hq, h1, h.trans (mul_le_mul_of_nonneg_left hx hr)⟩
  · exact ih x h1

/-- Schoenfeld (1976), Theorem 12. A published theorem that is not in Mathlib.
It is never declared as an axiom: results that use it take it as a hypothesis. -/
def Schoenfeld : Prop := ∀ x : ℝ, 2010760 ≤ x → ∃ p : ℕ, p.Prime ∧ x < p ∧ (p : ℝ) ≤ x + x / 16597

theorem gap_big (hS : Schoenfeld) : ∀ x : ℝ, 760 ≤ x → Gap (1026 / 1000) x := by
  have hr : (0 : ℝ) ≤ 1026 / 1000 := by norm_num
  refine link hr 773 (by norm_num) 760 (by norm_num) ?_
  refine link hr 787 (by norm_num) (773 : ℕ) (by norm_num) ?_
  refine link hr 797 (by norm_num) (787 : ℕ) (by norm_num) ?_
  refine link hr 811 (by norm_num) (797 : ℕ) (by norm_num) ?_
  refine link hr 829 (by norm_num) (811 : ℕ) (by norm_num) ?_
  refine link hr 839 (by norm_num) (829 : ℕ) (by norm_num) ?_
  refine link hr 859 (by norm_num) (839 : ℕ) (by norm_num) ?_
  refine link hr 881 (by norm_num) (859 : ℕ) (by norm_num) ?_
  refine link hr 887 (by norm_num) (881 : ℕ) (by norm_num) ?_
  refine link hr 907 (by norm_num) (887 : ℕ) (by norm_num) ?_
  refine link hr 929 (by norm_num) (907 : ℕ) (by norm_num) ?_
  refine link hr 953 (by norm_num) (929 : ℕ) (by norm_num) ?_
  refine link hr 977 (by norm_num) (953 : ℕ) (by norm_num) ?_
  refine link hr 997 (by norm_num) (977 : ℕ) (by norm_num) ?_
  refine link hr 1021 (by norm_num) (997 : ℕ) (by norm_num) ?_
  refine link hr 1039 (by norm_num) (1021 : ℕ) (by norm_num) ?_
  refine link hr 1063 (by norm_num) (1039 : ℕ) (by norm_num) ?_
  refine link hr 1087 (by norm_num) (1063 : ℕ) (by norm_num) ?_
  refine link hr 1109 (by norm_num) (1087 : ℕ) (by norm_num) ?_
  refine link hr 1129 (by norm_num) (1109 : ℕ) (by norm_num) ?_
  refine link hr 1153 (by norm_num) (1129 : ℕ) (by norm_num) ?_
  refine link hr 1181 (by norm_num) (1153 : ℕ) (by norm_num) ?_
  refine link hr 1201 (by norm_num) (1181 : ℕ) (by norm_num) ?_
  refine link hr 1231 (by norm_num) (1201 : ℕ) (by norm_num) ?_
  refine link hr 1259 (by norm_num) (1231 : ℕ) (by norm_num) ?_
  refine link hr 1291 (by norm_num) (1259 : ℕ) (by norm_num) ?_
  refine link hr 1321 (by norm_num) (1291 : ℕ) (by norm_num) ?_
  refine link hr 1327 (by norm_num) (1321 : ℕ) (by norm_num) ?_
  refine link hr 1361 (by norm_num) (1327 : ℕ) (by norm_num) ?_
  refine link hr 1381 (by norm_num) (1361 : ℕ) (by norm_num) ?_
  refine link hr 1409 (by norm_num) (1381 : ℕ) (by norm_num) ?_
  refine link hr 1439 (by norm_num) (1409 : ℕ) (by norm_num) ?_
  refine link hr 1471 (by norm_num) (1439 : ℕ) (by norm_num) ?_
  refine link hr 1499 (by norm_num) (1471 : ℕ) (by norm_num) ?_
  refine link hr 1531 (by norm_num) (1499 : ℕ) (by norm_num) ?_
  refine link hr 1567 (by norm_num) (1531 : ℕ) (by norm_num) ?_
  refine link hr 1607 (by norm_num) (1567 : ℕ) (by norm_num) ?_
  refine link hr 1637 (by norm_num) (1607 : ℕ) (by norm_num) ?_
  refine link hr 1669 (by norm_num) (1637 : ℕ) (by norm_num) ?_
  refine link hr 1709 (by norm_num) (1669 : ℕ) (by norm_num) ?_
  refine link hr 1753 (by norm_num) (1709 : ℕ) (by norm_num) ?_
  refine link hr 1789 (by norm_num) (1753 : ℕ) (by norm_num) ?_
  refine link hr 1831 (by norm_num) (1789 : ℕ) (by norm_num) ?_
  refine link hr 1877 (by norm_num) (1831 : ℕ) (by norm_num) ?_
  refine link hr 1913 (by norm_num) (1877 : ℕ) (by norm_num) ?_
  refine link hr 1951 (by norm_num) (1913 : ℕ) (by norm_num) ?_
  refine link hr 1999 (by norm_num) (1951 : ℕ) (by norm_num) ?_
  refine link hr 2039 (by norm_num) (1999 : ℕ) (by norm_num) ?_
  refine link hr 2089 (by norm_num) (2039 : ℕ) (by norm_num) ?_
  refine link hr 2143 (by norm_num) (2089 : ℕ) (by norm_num) ?_
  refine link hr 2179 (by norm_num) (2143 : ℕ) (by norm_num) ?_
  refine link hr 2221 (by norm_num) (2179 : ℕ) (by norm_num) ?_
  refine link hr 2273 (by norm_num) (2221 : ℕ) (by norm_num) ?_
  refine link hr 2311 (by norm_num) (2273 : ℕ) (by norm_num) ?_
  refine link hr 2371 (by norm_num) (2311 : ℕ) (by norm_num) ?_
  refine link hr 2423 (by norm_num) (2371 : ℕ) (by norm_num) ?_
  refine link hr 2477 (by norm_num) (2423 : ℕ) (by norm_num) ?_
  refine link hr 2539 (by norm_num) (2477 : ℕ) (by norm_num) ?_
  refine link hr 2593 (by norm_num) (2539 : ℕ) (by norm_num) ?_
  refine link hr 2659 (by norm_num) (2593 : ℕ) (by norm_num) ?_
  refine link hr 2719 (by norm_num) (2659 : ℕ) (by norm_num) ?_
  refine link hr 2789 (by norm_num) (2719 : ℕ) (by norm_num) ?_
  refine link hr 2861 (by norm_num) (2789 : ℕ) (by norm_num) ?_
  refine link hr 2927 (by norm_num) (2861 : ℕ) (by norm_num) ?_
  refine link hr 3001 (by norm_num) (2927 : ℕ) (by norm_num) ?_
  refine link hr 3079 (by norm_num) (3001 : ℕ) (by norm_num) ?_
  refine link hr 3137 (by norm_num) (3079 : ℕ) (by norm_num) ?_
  refine link hr 3217 (by norm_num) (3137 : ℕ) (by norm_num) ?_
  refine link hr 3299 (by norm_num) (3217 : ℕ) (by norm_num) ?_
  refine link hr 3373 (by norm_num) (3299 : ℕ) (by norm_num) ?_
  refine link hr 3457 (by norm_num) (3373 : ℕ) (by norm_num) ?_
  refine link hr 3541 (by norm_num) (3457 : ℕ) (by norm_num) ?_
  refine link hr 3631 (by norm_num) (3541 : ℕ) (by norm_num) ?_
  refine link hr 3719 (by norm_num) (3631 : ℕ) (by norm_num) ?_
  refine link hr 3803 (by norm_num) (3719 : ℕ) (by norm_num) ?_
  refine link hr 3889 (by norm_num) (3803 : ℕ) (by norm_num) ?_
  refine link hr 3989 (by norm_num) (3889 : ℕ) (by norm_num) ?_
  refine link hr 4091 (by norm_num) (3989 : ℕ) (by norm_num) ?_
  refine link hr 4177 (by norm_num) (4091 : ℕ) (by norm_num) ?_
  refine link hr 4283 (by norm_num) (4177 : ℕ) (by norm_num) ?_
  refine link hr 4391 (by norm_num) (4283 : ℕ) (by norm_num) ?_
  refine link hr 4493 (by norm_num) (4391 : ℕ) (by norm_num) ?_
  refine link hr 4603 (by norm_num) (4493 : ℕ) (by norm_num) ?_
  refine link hr 4721 (by norm_num) (4603 : ℕ) (by norm_num) ?_
  refine link hr 4831 (by norm_num) (4721 : ℕ) (by norm_num) ?_
  refine link hr 4951 (by norm_num) (4831 : ℕ) (by norm_num) ?_
  refine link hr 5077 (by norm_num) (4951 : ℕ) (by norm_num) ?_
  refine link hr 5209 (by norm_num) (5077 : ℕ) (by norm_num) ?_
  refine link hr 5333 (by norm_num) (5209 : ℕ) (by norm_num) ?_
  refine link hr 5471 (by norm_num) (5333 : ℕ) (by norm_num) ?_
  refine link hr 5591 (by norm_num) (5471 : ℕ) (by norm_num) ?_
  refine link hr 5717 (by norm_num) (5591 : ℕ) (by norm_num) ?_
  refine link hr 5861 (by norm_num) (5717 : ℕ) (by norm_num) ?_
  refine link hr 6011 (by norm_num) (5861 : ℕ) (by norm_num) ?_
  refine link hr 6163 (by norm_num) (6011 : ℕ) (by norm_num) ?_
  refine link hr 6323 (by norm_num) (6163 : ℕ) (by norm_num) ?_
  refine link hr 6481 (by norm_num) (6323 : ℕ) (by norm_num) ?_
  refine link hr 6637 (by norm_num) (6481 : ℕ) (by norm_num) ?_
  refine link hr 6803 (by norm_num) (6637 : ℕ) (by norm_num) ?_
  refine link hr 6977 (by norm_num) (6803 : ℕ) (by norm_num) ?_
  refine link hr 7151 (by norm_num) (6977 : ℕ) (by norm_num) ?_
  refine link hr 7333 (by norm_num) (7151 : ℕ) (by norm_num) ?_
  refine link hr 7523 (by norm_num) (7333 : ℕ) (by norm_num) ?_
  refine link hr 7717 (by norm_num) (7523 : ℕ) (by norm_num) ?_
  refine link hr 7907 (by norm_num) (7717 : ℕ) (by norm_num) ?_
  refine link hr 8111 (by norm_num) (7907 : ℕ) (by norm_num) ?_
  refine link hr 8317 (by norm_num) (8111 : ℕ) (by norm_num) ?_
  refine link hr 8527 (by norm_num) (8317 : ℕ) (by norm_num) ?_
  refine link hr 8747 (by norm_num) (8527 : ℕ) (by norm_num) ?_
  refine link hr 8971 (by norm_num) (8747 : ℕ) (by norm_num) ?_
  refine link hr 9203 (by norm_num) (8971 : ℕ) (by norm_num) ?_
  refine link hr 9439 (by norm_num) (9203 : ℕ) (by norm_num) ?_
  refine link hr 9679 (by norm_num) (9439 : ℕ) (by norm_num) ?_
  refine link hr 9929 (by norm_num) (9679 : ℕ) (by norm_num) ?_
  refine link hr 10181 (by norm_num) (9929 : ℕ) (by norm_num) ?_
  refine link hr 10433 (by norm_num) (10181 : ℕ) (by norm_num) ?_
  refine link hr 10691 (by norm_num) (10433 : ℕ) (by norm_num) ?_
  refine link hr 10957 (by norm_num) (10691 : ℕ) (by norm_num) ?_
  refine link hr 11239 (by norm_num) (10957 : ℕ) (by norm_num) ?_
  refine link hr 11527 (by norm_num) (11239 : ℕ) (by norm_num) ?_
  refine link hr 11821 (by norm_num) (11527 : ℕ) (by norm_num) ?_
  refine link hr 12119 (by norm_num) (11821 : ℕ) (by norm_num) ?_
  refine link hr 12433 (by norm_num) (12119 : ℕ) (by norm_num) ?_
  refine link hr 12743 (by norm_num) (12433 : ℕ) (by norm_num) ?_
  refine link hr 13063 (by norm_num) (12743 : ℕ) (by norm_num) ?_
  refine link hr 13399 (by norm_num) (13063 : ℕ) (by norm_num) ?_
  refine link hr 13729 (by norm_num) (13399 : ℕ) (by norm_num) ?_
  refine link hr 14083 (by norm_num) (13729 : ℕ) (by norm_num) ?_
  refine link hr 14449 (by norm_num) (14083 : ℕ) (by norm_num) ?_
  refine link hr 14821 (by norm_num) (14449 : ℕ) (by norm_num) ?_
  refine link hr 15199 (by norm_num) (14821 : ℕ) (by norm_num) ?_
  refine link hr 15583 (by norm_num) (15199 : ℕ) (by norm_num) ?_
  refine link hr 15973 (by norm_num) (15583 : ℕ) (by norm_num) ?_
  refine link hr 16381 (by norm_num) (15973 : ℕ) (by norm_num) ?_
  refine link hr 16787 (by norm_num) (16381 : ℕ) (by norm_num) ?_
  refine link hr 17209 (by norm_num) (16787 : ℕ) (by norm_num) ?_
  refine link hr 17627 (by norm_num) (17209 : ℕ) (by norm_num) ?_
  refine link hr 18077 (by norm_num) (17627 : ℕ) (by norm_num) ?_
  refine link hr 18541 (by norm_num) (18077 : ℕ) (by norm_num) ?_
  refine link hr 19013 (by norm_num) (18541 : ℕ) (by norm_num) ?_
  refine link hr 19507 (by norm_num) (19013 : ℕ) (by norm_num) ?_
  refine link hr 20011 (by norm_num) (19507 : ℕ) (by norm_num) ?_
  refine link hr 20521 (by norm_num) (20011 : ℕ) (by norm_num) ?_
  refine link hr 21031 (by norm_num) (20521 : ℕ) (by norm_num) ?_
  refine link hr 21577 (by norm_num) (21031 : ℕ) (by norm_num) ?_
  refine link hr 22133 (by norm_num) (21577 : ℕ) (by norm_num) ?_
  refine link hr 22699 (by norm_num) (22133 : ℕ) (by norm_num) ?_
  refine link hr 23279 (by norm_num) (22699 : ℕ) (by norm_num) ?_
  refine link hr 23879 (by norm_num) (23279 : ℕ) (by norm_num) ?_
  refine link hr 24499 (by norm_num) (23879 : ℕ) (by norm_num) ?_
  refine link hr 25127 (by norm_num) (24499 : ℕ) (by norm_num) ?_
  refine link hr 25771 (by norm_num) (25127 : ℕ) (by norm_num) ?_
  refine link hr 26437 (by norm_num) (25771 : ℕ) (by norm_num) ?_
  refine link hr 27109 (by norm_num) (26437 : ℕ) (by norm_num) ?_
  refine link hr 27809 (by norm_num) (27109 : ℕ) (by norm_num) ?_
  refine link hr 28517 (by norm_num) (27809 : ℕ) (by norm_num) ?_
  refine link hr 29251 (by norm_num) (28517 : ℕ) (by norm_num) ?_
  refine link hr 30011 (by norm_num) (29251 : ℕ) (by norm_num) ?_
  refine link hr 30781 (by norm_num) (30011 : ℕ) (by norm_num) ?_
  refine link hr 31573 (by norm_num) (30781 : ℕ) (by norm_num) ?_
  refine link hr 32381 (by norm_num) (31573 : ℕ) (by norm_num) ?_
  refine link hr 33211 (by norm_num) (32381 : ℕ) (by norm_num) ?_
  refine link hr 34061 (by norm_num) (33211 : ℕ) (by norm_num) ?_
  refine link hr 34939 (by norm_num) (34061 : ℕ) (by norm_num) ?_
  refine link hr 35839 (by norm_num) (34939 : ℕ) (by norm_num) ?_
  refine link hr 36767 (by norm_num) (35839 : ℕ) (by norm_num) ?_
  refine link hr 37717 (by norm_num) (36767 : ℕ) (by norm_num) ?_
  refine link hr 38693 (by norm_num) (37717 : ℕ) (by norm_num) ?_
  refine link hr 39679 (by norm_num) (38693 : ℕ) (by norm_num) ?_
  refine link hr 40709 (by norm_num) (39679 : ℕ) (by norm_num) ?_
  refine link hr 41761 (by norm_num) (40709 : ℕ) (by norm_num) ?_
  refine link hr 42841 (by norm_num) (41761 : ℕ) (by norm_num) ?_
  refine link hr 43951 (by norm_num) (42841 : ℕ) (by norm_num) ?_
  refine link hr 45083 (by norm_num) (43951 : ℕ) (by norm_num) ?_
  refine link hr 46237 (by norm_num) (45083 : ℕ) (by norm_num) ?_
  refine link hr 47431 (by norm_num) (46237 : ℕ) (by norm_num) ?_
  refine link hr 48661 (by norm_num) (47431 : ℕ) (by norm_num) ?_
  refine link hr 49921 (by norm_num) (48661 : ℕ) (by norm_num) ?_
  refine link hr 51217 (by norm_num) (49921 : ℕ) (by norm_num) ?_
  refine link hr 52543 (by norm_num) (51217 : ℕ) (by norm_num) ?_
  refine link hr 53899 (by norm_num) (52543 : ℕ) (by norm_num) ?_
  refine link hr 55291 (by norm_num) (53899 : ℕ) (by norm_num) ?_
  refine link hr 56713 (by norm_num) (55291 : ℕ) (by norm_num) ?_
  refine link hr 58171 (by norm_num) (56713 : ℕ) (by norm_num) ?_
  refine link hr 59671 (by norm_num) (58171 : ℕ) (by norm_num) ?_
  refine link hr 61211 (by norm_num) (59671 : ℕ) (by norm_num) ?_
  refine link hr 62801 (by norm_num) (61211 : ℕ) (by norm_num) ?_
  refine link hr 64433 (by norm_num) (62801 : ℕ) (by norm_num) ?_
  refine link hr 66107 (by norm_num) (64433 : ℕ) (by norm_num) ?_
  refine link hr 67819 (by norm_num) (66107 : ℕ) (by norm_num) ?_
  refine link hr 69557 (by norm_num) (67819 : ℕ) (by norm_num) ?_
  refine link hr 71363 (by norm_num) (69557 : ℕ) (by norm_num) ?_
  refine link hr 73189 (by norm_num) (71363 : ℕ) (by norm_num) ?_
  refine link hr 75083 (by norm_num) (73189 : ℕ) (by norm_num) ?_
  refine link hr 77029 (by norm_num) (75083 : ℕ) (by norm_num) ?_
  refine link hr 79031 (by norm_num) (77029 : ℕ) (by norm_num) ?_
  refine link hr 81083 (by norm_num) (79031 : ℕ) (by norm_num) ?_
  refine link hr 83177 (by norm_num) (81083 : ℕ) (by norm_num) ?_
  refine link hr 85333 (by norm_num) (83177 : ℕ) (by norm_num) ?_
  refine link hr 87547 (by norm_num) (85333 : ℕ) (by norm_num) ?_
  refine link hr 89821 (by norm_num) (87547 : ℕ) (by norm_num) ?_
  refine link hr 92153 (by norm_num) (89821 : ℕ) (by norm_num) ?_
  refine link hr 94547 (by norm_num) (92153 : ℕ) (by norm_num) ?_
  refine link hr 97003 (by norm_num) (94547 : ℕ) (by norm_num) ?_
  refine link hr 99523 (by norm_num) (97003 : ℕ) (by norm_num) ?_
  refine link hr 102107 (by norm_num) (99523 : ℕ) (by norm_num) ?_
  refine link hr 104761 (by norm_num) (102107 : ℕ) (by norm_num) ?_
  refine link hr 107473 (by norm_num) (104761 : ℕ) (by norm_num) ?_
  refine link hr 110261 (by norm_num) (107473 : ℕ) (by norm_num) ?_
  refine link hr 113123 (by norm_num) (110261 : ℕ) (by norm_num) ?_
  refine link hr 116047 (by norm_num) (113123 : ℕ) (by norm_num) ?_
  refine link hr 119057 (by norm_num) (116047 : ℕ) (by norm_num) ?_
  refine link hr 122149 (by norm_num) (119057 : ℕ) (by norm_num) ?_
  refine link hr 125311 (by norm_num) (122149 : ℕ) (by norm_num) ?_
  refine link hr 128563 (by norm_num) (125311 : ℕ) (by norm_num) ?_
  refine link hr 131899 (by norm_num) (128563 : ℕ) (by norm_num) ?_
  refine link hr 135319 (by norm_num) (131899 : ℕ) (by norm_num) ?_
  refine link hr 138829 (by norm_num) (135319 : ℕ) (by norm_num) ?_
  refine link hr 142433 (by norm_num) (138829 : ℕ) (by norm_num) ?_
  refine link hr 146117 (by norm_num) (142433 : ℕ) (by norm_num) ?_
  refine link hr 149911 (by norm_num) (146117 : ℕ) (by norm_num) ?_
  refine link hr 153763 (by norm_num) (149911 : ℕ) (by norm_num) ?_
  refine link hr 157747 (by norm_num) (153763 : ℕ) (by norm_num) ?_
  refine link hr 161839 (by norm_num) (157747 : ℕ) (by norm_num) ?_
  refine link hr 166043 (by norm_num) (161839 : ℕ) (by norm_num) ?_
  refine link hr 170353 (by norm_num) (166043 : ℕ) (by norm_num) ?_
  refine link hr 174773 (by norm_num) (170353 : ℕ) (by norm_num) ?_
  refine link hr 179317 (by norm_num) (174773 : ℕ) (by norm_num) ?_
  refine link hr 183979 (by norm_num) (179317 : ℕ) (by norm_num) ?_
  refine link hr 188753 (by norm_num) (183979 : ℕ) (by norm_num) ?_
  refine link hr 193649 (by norm_num) (188753 : ℕ) (by norm_num) ?_
  refine link hr 198673 (by norm_num) (193649 : ℕ) (by norm_num) ?_
  refine link hr 203821 (by norm_num) (198673 : ℕ) (by norm_num) ?_
  refine link hr 209089 (by norm_num) (203821 : ℕ) (by norm_num) ?_
  refine link hr 214519 (by norm_num) (209089 : ℕ) (by norm_num) ?_
  refine link hr 220063 (by norm_num) (214519 : ℕ) (by norm_num) ?_
  refine link hr 225781 (by norm_num) (220063 : ℕ) (by norm_num) ?_
  refine link hr 231643 (by norm_num) (225781 : ℕ) (by norm_num) ?_
  refine link hr 237631 (by norm_num) (231643 : ℕ) (by norm_num) ?_
  refine link hr 243809 (by norm_num) (237631 : ℕ) (by norm_num) ?_
  refine link hr 250147 (by norm_num) (243809 : ℕ) (by norm_num) ?_
  refine link hr 256643 (by norm_num) (250147 : ℕ) (by norm_num) ?_
  refine link hr 263303 (by norm_num) (256643 : ℕ) (by norm_num) ?_
  refine link hr 270143 (by norm_num) (263303 : ℕ) (by norm_num) ?_
  refine link hr 277163 (by norm_num) (270143 : ℕ) (by norm_num) ?_
  refine link hr 284369 (by norm_num) (277163 : ℕ) (by norm_num) ?_
  refine link hr 291751 (by norm_num) (284369 : ℕ) (by norm_num) ?_
  refine link hr 299333 (by norm_num) (291751 : ℕ) (by norm_num) ?_
  refine link hr 307103 (by norm_num) (299333 : ℕ) (by norm_num) ?_
  refine link hr 315083 (by norm_num) (307103 : ℕ) (by norm_num) ?_
  refine link hr 323273 (by norm_num) (315083 : ℕ) (by norm_num) ?_
  refine link hr 331663 (by norm_num) (323273 : ℕ) (by norm_num) ?_
  refine link hr 340283 (by norm_num) (331663 : ℕ) (by norm_num) ?_
  refine link hr 349121 (by norm_num) (340283 : ℕ) (by norm_num) ?_
  refine link hr 358181 (by norm_num) (349121 : ℕ) (by norm_num) ?_
  refine link hr 367469 (by norm_num) (358181 : ℕ) (by norm_num) ?_
  refine link hr 377021 (by norm_num) (367469 : ℕ) (by norm_num) ?_
  refine link hr 386809 (by norm_num) (377021 : ℕ) (by norm_num) ?_
  refine link hr 396833 (by norm_num) (386809 : ℕ) (by norm_num) ?_
  refine link hr 407149 (by norm_num) (396833 : ℕ) (by norm_num) ?_
  refine link hr 417733 (by norm_num) (407149 : ℕ) (by norm_num) ?_
  refine link hr 428579 (by norm_num) (417733 : ℕ) (by norm_num) ?_
  refine link hr 439709 (by norm_num) (428579 : ℕ) (by norm_num) ?_
  refine link hr 451109 (by norm_num) (439709 : ℕ) (by norm_num) ?_
  refine link hr 462827 (by norm_num) (451109 : ℕ) (by norm_num) ?_
  refine link hr 474857 (by norm_num) (462827 : ℕ) (by norm_num) ?_
  refine link hr 487187 (by norm_num) (474857 : ℕ) (by norm_num) ?_
  refine link hr 499853 (by norm_num) (487187 : ℕ) (by norm_num) ?_
  refine link hr 512849 (by norm_num) (499853 : ℕ) (by norm_num) ?_
  refine link hr 526159 (by norm_num) (512849 : ℕ) (by norm_num) ?_
  refine link hr 539839 (by norm_num) (526159 : ℕ) (by norm_num) ?_
  refine link hr 553873 (by norm_num) (539839 : ℕ) (by norm_num) ?_
  refine link hr 568273 (by norm_num) (553873 : ℕ) (by norm_num) ?_
  refine link hr 583031 (by norm_num) (568273 : ℕ) (by norm_num) ?_
  refine link hr 598189 (by norm_num) (583031 : ℕ) (by norm_num) ?_
  refine link hr 613741 (by norm_num) (598189 : ℕ) (by norm_num) ?_
  refine link hr 629689 (by norm_num) (613741 : ℕ) (by norm_num) ?_
  refine link hr 646039 (by norm_num) (629689 : ℕ) (by norm_num) ?_
  refine link hr 662833 (by norm_num) (646039 : ℕ) (by norm_num) ?_
  refine link hr 680059 (by norm_num) (662833 : ℕ) (by norm_num) ?_
  refine link hr 697733 (by norm_num) (680059 : ℕ) (by norm_num) ?_
  refine link hr 715873 (by norm_num) (697733 : ℕ) (by norm_num) ?_
  refine link hr 734479 (by norm_num) (715873 : ℕ) (by norm_num) ?_
  refine link hr 753569 (by norm_num) (734479 : ℕ) (by norm_num) ?_
  refine link hr 773159 (by norm_num) (753569 : ℕ) (by norm_num) ?_
  refine link hr 793253 (by norm_num) (773159 : ℕ) (by norm_num) ?_
  refine link hr 813871 (by norm_num) (793253 : ℕ) (by norm_num) ?_
  refine link hr 835019 (by norm_num) (813871 : ℕ) (by norm_num) ?_
  refine link hr 856721 (by norm_num) (835019 : ℕ) (by norm_num) ?_
  refine link hr 878989 (by norm_num) (856721 : ℕ) (by norm_num) ?_
  refine link hr 901841 (by norm_num) (878989 : ℕ) (by norm_num) ?_
  refine link hr 925279 (by norm_num) (901841 : ℕ) (by norm_num) ?_
  refine link hr 949307 (by norm_num) (925279 : ℕ) (by norm_num) ?_
  refine link hr 973957 (by norm_num) (949307 : ℕ) (by norm_num) ?_
  refine link hr 999269 (by norm_num) (973957 : ℕ) (by norm_num) ?_
  refine link hr 1025239 (by norm_num) (999269 : ℕ) (by norm_num) ?_
  refine link hr 1051889 (by norm_num) (1025239 : ℕ) (by norm_num) ?_
  refine link hr 1079233 (by norm_num) (1051889 : ℕ) (by norm_num) ?_
  refine link hr 1107269 (by norm_num) (1079233 : ℕ) (by norm_num) ?_
  refine link hr 1136053 (by norm_num) (1107269 : ℕ) (by norm_num) ?_
  refine link hr 1165583 (by norm_num) (1136053 : ℕ) (by norm_num) ?_
  refine link hr 1195849 (by norm_num) (1165583 : ℕ) (by norm_num) ?_
  refine link hr 1226899 (by norm_num) (1195849 : ℕ) (by norm_num) ?_
  refine link hr 1258787 (by norm_num) (1226899 : ℕ) (by norm_num) ?_
  refine link hr 1291501 (by norm_num) (1258787 : ℕ) (by norm_num) ?_
  refine link hr 1325063 (by norm_num) (1291501 : ℕ) (by norm_num) ?_
  refine link hr 1359509 (by norm_num) (1325063 : ℕ) (by norm_num) ?_
  refine link hr 1394849 (by norm_num) (1359509 : ℕ) (by norm_num) ?_
  refine link hr 1431113 (by norm_num) (1394849 : ℕ) (by norm_num) ?_
  refine link hr 1468277 (by norm_num) (1431113 : ℕ) (by norm_num) ?_
  refine link hr 1506443 (by norm_num) (1468277 : ℕ) (by norm_num) ?_
  refine link hr 1545587 (by norm_num) (1506443 : ℕ) (by norm_num) ?_
  refine link hr 1585769 (by norm_num) (1545587 : ℕ) (by norm_num) ?_
  refine link hr 1626983 (by norm_num) (1585769 : ℕ) (by norm_num) ?_
  refine link hr 1669279 (by norm_num) (1626983 : ℕ) (by norm_num) ?_
  refine link hr 1712639 (by norm_num) (1669279 : ℕ) (by norm_num) ?_
  refine link hr 1757153 (by norm_num) (1712639 : ℕ) (by norm_num) ?_
  refine link hr 1802837 (by norm_num) (1757153 : ℕ) (by norm_num) ?_
  refine link hr 1849699 (by norm_num) (1802837 : ℕ) (by norm_num) ?_
  refine link hr 1897787 (by norm_num) (1849699 : ℕ) (by norm_num) ?_
  refine link hr 1947119 (by norm_num) (1897787 : ℕ) (by norm_num) ?_
  refine link hr 1997731 (by norm_num) (1947119 : ℕ) (by norm_num) ?_
  refine link hr 2049667 (by norm_num) (1997731 : ℕ) (by norm_num) ?_
  intro x hx
  have hx' : (2010760 : ℝ) ≤ x := le_trans (by norm_num) hx
  obtain ⟨p, hp, h1, h2⟩ := hS x hx'
  exact ⟨p, hp, h1, by linarith⟩

theorem gap_mid : ∀ x : ℝ, 196 ≤ x → x < 764 → Gap (11 / 10) x := by
  have hr : (0 : ℝ) ≤ 11 / 10 := by norm_num
  have : ∀ x : ℝ, 196 ≤ x → (x < 764 → Gap (11 / 10) x) := by
    intro x h0 hx
    rcases lt_or_ge x 211 with h | h211
    · exact ⟨211, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 229 with h | h229
    · exact ⟨229, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 251 with h | h251
    · exact ⟨251, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 271 with h | h271
    · exact ⟨271, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 293 with h | h293
    · exact ⟨293, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 317 with h | h317
    · exact ⟨317, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 347 with h | h347
    · exact ⟨347, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 379 with h | h379
    · exact ⟨379, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 409 with h | h409
    · exact ⟨409, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 449 with h | h449
    · exact ⟨449, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 491 with h | h491
    · exact ⟨491, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 523 with h | h523
    · exact ⟨523, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 571 with h | h571
    · exact ⟨571, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 619 with h | h619
    · exact ⟨619, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 677 with h | h677
    · exact ⟨677, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 743 with h | h743
    · exact ⟨743, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    rcases lt_or_ge x 811 with h | h811
    · exact ⟨811, by norm_num, by exact_mod_cast h, by push_cast; linarith⟩
    linarith
  exact this
