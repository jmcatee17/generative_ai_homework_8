-- Run: paste this file into https://live.lean-lang.org (no install needed).
-- Expected: no errors. Uncomment the last two examples to see rfl fail.
-- rfl is short for reflexivity: anything equals itself (x = x).
-- Lean evaluates both sides; if the results are the same, the proof is done.
-- Read ":= rfl" as "the proof is: compute both sides and see."
example : 2 + 2 = 4 := rfl
example : 10 * 10 = 100 := rfl
example : [1, 2] ++ [3] = [1, 2, 3] := rfl
example : "ab" ++ "c" = "abc" := rfl
example (n : Nat) : n + 0 = n := rfl

-- These two are REJECTED if you uncomment them:
-- example : 2 + 2 = 5 := rfl                 -- the sides compute to 4 and 5
-- example (n : Nat) : 0 + n = n := rfl       -- true, but not by computation
--                                            -- alone; see zero_add' in
--                                            -- part1_lean/Accept.lean
