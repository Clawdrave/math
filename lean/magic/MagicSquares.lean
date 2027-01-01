import MagicLimits

open Finset

/-- A square written as one flat list, row by row. -/
def ofList (n : ℕ) (l : List ℕ) (i j : Fin n) : ℕ := l.getD (i * n + j) 0

theorem magic_of (n P : ℕ) (l : List ℕ) (hl : l.length = n * n) (hd : l.Nodup) (h0 : ∀ x ∈ l, 0 < x)
    (h1 : ∀ i, ∏ j, ofList n l i j = P) (h2 : ∀ j, ∏ i, ofList n l i j = P)
    (h3 : ∏ i, ofList n l i i = P) (h4 : ∏ i, ofList n l i (Fin.rev i) = P) : Magic n (ofList n l) := by
  have hb : ∀ i j : Fin n, (i : ℕ) * n + j < l.length := by
    intro i j; rw [hl]
    calc (i : ℕ) * n + j < i * n + n := by omega
      _ = (i + 1) * n := by ring
      _ ≤ n * n := Nat.mul_le_mul_right _ i.2
  have he : ∀ i j : Fin n, ofList n l i j = l[(i : ℕ) * n + j]'(hb i j) := by
    intro i j; simp [ofList, hb i j]
  refine ⟨fun i j => ?_, fun i j i' j' h => ?_, P, h1, h2, h3, h4⟩
  · rw [he]; exact h0 _ (List.getElem_mem _)
  · rw [he, he, hd.getElem_inj_iff] at h
    have hn : 0 < n := lt_of_le_of_lt (Nat.zero_le _) i.2
    have a : ((i : ℕ) * n + j) / n = (i' * n + j') / n := by rw [h]
    have b : ((i : ℕ) * n + j) % n = (i' * n + j') % n := by rw [h]
    rw [mul_comm, mul_comm (i' : ℕ), Nat.mul_add_div hn, Nat.mul_add_div hn, Nat.div_eq_of_lt j.2, Nat.div_eq_of_lt j'.2] at a
    rw [mul_comm, mul_comm (i' : ℕ), Nat.mul_add_mod, Nat.mul_add_mod, Nat.mod_eq_of_lt j.2, Nat.mod_eq_of_lt j'.2] at b
    exact ⟨Fin.ext (by omega), Fin.ext b⟩

def square_8 : List ℕ := [
  4, 20, 81, 105, 78, 110, 32, 7,
  91, 33, 100, 8, 5, 48, 108, 21,
  112, 27, 104, 1, 44, 15, 84, 75,
  3, 90, 98, 50, 64, 26, 9, 66,
  54, 40, 2, 117, 42, 70, 55, 16,
  80, 13, 11, 96, 45, 63, 14, 30,
  99, 56, 60, 36, 35, 6, 10, 52,
  25, 28, 12, 77, 18, 24, 65, 72]

/-- The smallest possible largest number for size 8 is exactly 117. -/
theorem limit_8 : Limit 8 117 :=
  ⟨⟨ofList 8 square_8, magic_of 8 1307674368000 square_8 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_8⟩

def square_9 : List ℕ := [
  88, 96, 63, 85, 26, 45, 112, 15, 3,
  36, 75, 136, 35, 9, 132, 13, 32, 42,
  34, 147, 117, 108, 128, 1, 66, 20, 25,
  6, 80, 24, 12, 55, 18, 119, 126, 130,
  81, 8, 22, 14, 102, 40, 150, 78, 28,
  104, 11, 30, 60, 10, 98, 27, 68, 72,
  50, 54, 70, 52, 21, 64, 4, 99, 51,
  7, 39, 120, 48, 56, 153, 90, 5, 44,
  140, 17, 2, 33, 135, 65, 16, 84, 144]

/-- The smallest possible largest number for size 9 is exactly 153. -/
theorem limit_9 : Limit 9 153 :=
  ⟨⟨ofList 9 square_9, magic_of 9 266765571072000 square_9 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_9⟩

def square_10 : List ℕ := [
  26, 55, 189, 160, 76, 28, 18, 51, 30, 60,
  135, 72, 112, 52, 21, 4, 34, 99, 95, 100,
  80, 136, 19, 5, 104, 165, 162, 140, 6, 63,
  133, 27, 130, 45, 22, 168, 20, 40, 153, 16,
  128, 12, 170, 114, 25, 78, 110, 7, 42, 81,
  105, 180, 3, 66, 126, 17, 64, 50, 156, 38,
  1, 152, 54, 108, 68, 125, 147, 24, 88, 65,
  90, 175, 44, 85, 9, 171, 39, 96, 56, 8,
  33, 2, 75, 14, 144, 48, 190, 117, 120, 119,
  102, 91, 32, 84, 150, 36, 10, 57, 15, 132]

/-- The smallest possible largest number for size 10 is exactly 190. -/
theorem limit_10 : Limit 10 190 :=
  ⟨⟨ofList 10 square_10, magic_of 10 152056375511040000 square_10 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_10⟩

def square_11 : List ℕ := [
  154, 9, 90, 140, 96, 200, 3, 143, 68, 76, 63,
  17, 57, 8, 49, 77, 108, 156, 40, 125, 192, 99,
  189, 198, 144, 5, 20, 32, 88, 175, 38, 39, 119,
  210, 85, 196, 216, 80, 19, 135, 4, 121, 12, 52,
  100, 84, 33, 120, 65, 16, 204, 21, 56, 27, 209,
  128, 44, 34, 104, 126, 165, 6, 133, 81, 70, 25,
  228, 180, 28, 11, 14, 51, 50, 162, 13, 220, 224,
  60, 10, 78, 55, 36, 147, 95, 136, 42, 132, 48,
  1, 208, 75, 152, 187, 15, 231, 24, 168, 105, 72,
  22, 112, 110, 102, 171, 182, 64, 45, 18, 7, 150,
  117, 35, 114, 54, 30, 66, 98, 176, 160, 170, 2]

/-- The smallest possible largest number for size 11 is exactly 231. -/
theorem limit_11 : Limit 11 231 :=
  ⟨⟨ofList 11 square_11, magic_of 11 46833363657400320000 square_11 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_11⟩

def square_12 : List ℕ := [
  253, 180, 35, 208, 24, 68, 11, 10, 228, 243, 196, 50,
  114, 238, 3, 220, 117, 30, 98, 160, 207, 44, 45, 80,
  224, 225, 48, 70, 51, 90, 152, 27, 65, 28, 121, 46,
  125, 128, 138, 25, 266, 147, 99, 78, 96, 17, 6, 198,
  18, 56, 104, 132, 135, 15, 230, 255, 154, 140, 57, 16,
  270, 19, 102, 161, 60, 176, 39, 7, 21, 165, 192, 200,
  2, 9, 66, 170, 210, 276, 40, 76, 150, 168, 156, 231,
  22, 120, 245, 38, 77, 52, 250, 216, 136, 36, 23, 54,
  195, 55, 264, 72, 8, 171, 126, 175, 1, 184, 240, 119,
  34, 69, 95, 42, 64, 105, 4, 242, 189, 260, 100, 108,
  252, 33, 144, 12, 115, 20, 272, 84, 275, 190, 63, 13,
  112, 182, 75, 81, 110, 88, 162, 92, 32, 5, 85, 133]

/-- The smallest possible largest number for size 12 is exactly 276. -/
theorem limit_12 : Limit 12 276 :=
  ⟨⟨ofList 12 square_12, magic_of 12 32315020923606220800000 square_12 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_12⟩

def square_13 : List ℕ := [
  54, 161, 288, 112, 52, 143, 98, 250, 3, 342, 176, 153, 25,
  20, 190, 36, 350, 243, 24, 308, 338, 34, 4, 253, 168, 210,
  162, 15, 343, 88, 119, 325, 76, 11, 320, 208, 135, 8, 207,
  175, 273, 240, 17, 198, 7, 60, 48, 114, 299, 70, 192, 99,
  13, 84, 242, 345, 75, 40, 312, 72, 147, 189, 5, 304, 136,
  110, 102, 2, 171, 260, 336, 120, 22, 252, 140, 126, 115, 78,
  12, 9, 57, 80, 69, 96, 180, 196, 169, 300, 340, 231, 77,
  286, 56, 50, 195, 6, 204, 14, 230, 297, 144, 152, 315, 28,
  49, 200, 117, 32, 19, 276, 45, 306, 66, 220, 39, 105, 224,
  228, 330, 238, 91, 160, 35, 46, 42, 16, 33, 270, 130, 108,
  322, 104, 90, 63, 154, 81, 234, 10, 280, 170, 64, 55, 38,
  255, 44, 65, 132, 128, 133, 30, 324, 138, 294, 21, 26, 100,
  256, 216, 184, 27, 245, 165, 187, 266, 125, 1, 182, 18, 156]

/-- The smallest possible largest number for size 13 is exactly 350. -/
theorem limit_13 : Limit 13 350 :=
  ⟨⟨ofList 13 square_13, magic_of 13 35288002848577993113600000 square_13 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_13⟩

def square_14 : List ℕ := [
  204, 130, 184, 81, 6, 400, 75, 112, 80, 363, 58, 273, 133, 63,
  396, 49, 96, 153, 232, 70, 22, 270, 10, 23, 208, 315, 325, 228,
  180, 36, 116, 392, 253, 105, 169, 114, 297, 3, 30, 160, 175, 272,
  245, 351, 1, 92, 48, 143, 125, 224, 87, 255, 99, 95, 384, 252,
  100, 378, 357, 64, 285, 174, 230, 176, 52, 90, 364, 21, 11, 45,
  338, 165, 190, 348, 306, 7, 108, 330, 28, 210, 5, 368, 84, 120,
  171, 68, 110, 26, 98, 216, 324, 276, 154, 260, 280, 29, 4, 375,
  12, 290, 240, 65, 77, 220, 266, 117, 170, 243, 168, 24, 140, 46,
  20, 76, 182, 275, 162, 221, 256, 147, 350, 8, 345, 27, 261, 44,
  55, 115, 42, 264, 150, 405, 343, 145, 304, 104, 102, 312, 72, 2,
  138, 352, 225, 9, 128, 19, 51, 50, 156, 203, 60, 385, 234, 294,
  14, 126, 132, 200, 91, 56, 319, 17, 54, 320, 57, 300, 207, 390,
  144, 32, 195, 399, 250, 69, 16, 15, 135, 196, 231, 136, 66, 377,
  406, 25, 189, 35, 39, 192, 18, 78, 322, 380, 360, 33, 340, 88]

/-- The smallest possible largest number for size 14 is exactly 406. -/
theorem limit_14 : Limit 14 406 :=
  ⟨⟨ofList 14 square_14, magic_of 14 30700562478262854008832000000 square_14 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_14⟩

def square_16 : List ℕ := [
  252, 230, 13, 128, 448, 85, 341, 81, 220, 50, 510, 304, 27, 441, 143, 87,
  209, 455, 145, 63, 216, 372, 357, 48, 384, 322, 78, 132, 125, 4, 204, 165,
  348, 72, 170, 110, 11, 308, 196, 162, 171, 100, 80, 117, 92, 312, 434, 255,
  160, 425, 378, 319, 345, 2, 405, 21, 248, 512, 55, 33, 91, 504, 221, 228,
  22, 456, 396, 93, 528, 40, 28, 390, 119, 182, 522, 525, 150, 9, 368, 102,
  5, 112, 480, 207, 135, 342, 34, 364, 315, 363, 272, 217, 18, 29, 440, 520,
  54, 242, 392, 104, 195, 189, 6, 493, 46, 360, 385, 51, 124, 76, 450, 320,
  130, 459, 44, 175, 285, 184, 90, 77, 45, 153, 39, 64, 462, 186, 464, 224,
  154, 20, 286, 114, 527, 495, 276, 200, 234, 3, 36, 203, 288, 408, 70, 420,
  289, 377, 414, 8, 49, 280, 418, 176, 42, 120, 465, 52, 198, 400, 15, 486,
  351, 12, 323, 324, 16, 231, 250, 310, 60, 58, 56, 540, 416, 391, 98, 121,
  496, 105, 108, 260, 32, 192, 435, 75, 476, 187, 152, 115, 539, 429, 243, 1,
  144, 62, 375, 126, 442, 232, 208, 506, 25, 57, 147, 30, 306, 99, 88, 336,
  245, 84, 31, 374, 261, 225, 256, 38, 484, 468, 69, 270, 68, 240, 10, 273,
  300, 66, 96, 340, 35, 507, 297, 168, 174, 279, 264, 238, 190, 140, 24, 23,
  138, 432, 14, 210, 330, 17, 26, 136, 156, 294, 180, 352, 116, 275, 513, 155]

/-- The smallest possible largest number for size 16 is exactly 540. -/
theorem limit_16 : Limit 16 540 :=
  ⟨⟨ofList 16 square_16, magic_of 16 25627847138854526115244670976000000 square_16 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_16⟩

def square_17 : List ℕ := [
  512, 190, 117, 392, 77, 56, 95, 405, 161, 510, 100, 174, 372, 130, 484, 459, 3,
  5, 343, 232, 273, 34, 513, 104, 616, 400, 495, 408, 62, 135, 30, 69, 330, 608,
  360, 15, 80, 114, 448, 620, 160, 145, 231, 399, 264, 49, 289, 585, 234, 23, 99,
  272, 91, 147, 81, 285, 494, 20, 256, 58, 90, 525, 110, 138, 66, 440, 476, 279,
  9, 522, 36, 600, 247, 18, 306, 490, 68, 220, 186, 437, 128, 70, 420, 182, 605,
  323, 25, 250, 51, 176, 414, 364, 390, 266, 12, 261, 120, 352, 28, 217, 462, 324,
  207, 528, 442, 63, 248, 520, 198, 14, 152, 570, 150, 126, 50, 441, 340, 22, 116,
  57, 93, 460, 580, 27, 363, 72, 76, 576, 119, 210, 320, 539, 595, 180, 26, 65,
  42, 544, 589, 550, 112, 493, 55, 416, 245, 286, 46, 189, 45, 192, 243, 6, 475,
  315, 187, 84, 304, 319, 98, 288, 230, 39, 155, 48, 500, 143, 54, 140, 456, 153,
  434, 260, 297, 1, 432, 425, 532, 357, 312, 224, 33, 154, 270, 551, 4, 375, 368,
  44, 504, 32, 308, 125, 252, 170, 486, 465, 13, 38, 561, 133, 345, 406, 480, 52,
  275, 228, 385, 624, 540, 336, 483, 19, 165, 348, 102, 17, 78, 496, 7, 144, 350,
  594, 450, 21, 527, 115, 300, 29, 121, 8, 64, 208, 171, 380, 255, 468, 196, 588,
  455, 108, 627, 132, 221, 2, 567, 10, 225, 322, 418, 384, 203, 96, 200, 310, 238,
  560, 16, 612, 184, 378, 11, 341, 85, 162, 105, 546, 195, 60, 88, 361, 290, 280,
  377, 253, 40, 75, 35, 240, 175, 558, 374, 216, 294, 156, 168, 209, 136, 342, 24]

/-- The smallest possible largest number for size 17 is exactly 627. -/
theorem limit_17 : Limit 17 627 :=
  ⟨⟨ofList 17 square_17, magic_of 17 34085036694676519733275412398080000000 square_17 (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    by decide +kernel⟩, lower_17⟩

#print axioms limit_8
#print axioms limit_9
#print axioms limit_10
#print axioms limit_11
#print axioms limit_12
#print axioms limit_13
#print axioms limit_14
#print axioms lower_15
#print axioms limit_16
#print axioms limit_17
