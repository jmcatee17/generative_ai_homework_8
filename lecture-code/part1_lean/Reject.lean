-- Run: paste this file into https://live.lean-lang.org (no install needed).
-- Expected: three errors, one per example.
-- Part 1: the same file with one line of each proof broken.
-- Every `example` below is rejected. Fluent, confident, wrong: the kernel
-- does not care how plausible it sounds.

-- Wrong arithmetic.
example : 2 + 2 = 5 := rfl

-- Right lemma, wrong statement: subtraction on Nat is not commutative.
example (a b : Nat) : a - b = b - a :=
  Nat.add_comm a b

-- The induction step is simply asserted.
example (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ k ih => rfl
