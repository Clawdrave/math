import Final
open Finset
-- the definitions behave: small true values, and a set that fails to cover
example : D 0 = 0 := by have := D_le_sq 0; omega
example : 1 ≤ D 1 := by
  obtain ⟨S, ⟨_, h⟩, hc⟩ := D_spec 1
  rw [← hc]
  rcases h (0,0) (by simp [grid]) with h | ⟨p, hp, _⟩
  · exact card_pos.2 ⟨_, h⟩
  · exact card_pos.2 ⟨_, hp⟩
-- two points never cover the 2 x 2 grid
example : ¬ Covered {(0,0),(1,1)} (0,1) := by simp [Covered, OnLine]
#print dominating_64
#print Schoenfeld
#print D
#print Dominates
#print Covered
#print OnLine
