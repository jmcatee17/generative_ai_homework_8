-- Run: paste this file into https://live.lean-lang.org (no install needed).
-- Expected: no errors and no output.
-- Part 1: the referee is not another model.
-- Paste into https://live.lean-lang.org or run `lean Accept.lean`.
-- No output means the kernel accepted every proof.

-- A fact checked by computation.
example : 2 + 2 = 4 := rfl

-- A general statement, proved by citing a library lemma.
theorem swap_add (a b : Nat) : a + b = b + a :=
  Nat.add_comm a b

-- A proof by induction, written step by step.
theorem zero_add' (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ k ih => rw [Nat.add_succ, ih]
