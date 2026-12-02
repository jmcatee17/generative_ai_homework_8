-- Run: paste this file into https://live.lean-lang.org (no install needed).
-- Expected: no errors. Uncomment the marked example to see rfl fail.
-- How Lean defines the natural numbers and addition (a copy, in its own
-- namespace so it does not clash with the built-in Nat).
namespace My

inductive Nat where
  | zero : Nat                 -- 0 is a natural number
  | succ (n : Nat) : Nat       -- if n is one, so is n + 1

-- Addition looks at its SECOND argument.
def add : Nat → Nat → Nat
  | n, .zero   => n                    -- n + 0     = n
  | n, .succ m => .succ (add n m)      -- n + (m+1) = (n + m) + 1

-- n + 0 = n: the first rule applies whatever n is, so rfl works.
example (n : Nat) : add n .zero = n := rfl

-- 0 + n = n: which rule applies depends on whether n is zero or succ.
-- n is unknown, so neither rule fires and there is nothing to compute.
-- Uncomment to see rfl fail:
-- example (n : Nat) : add .zero n = n := rfl

-- Once n is concrete, computation works again.
example : add .zero (.succ (.succ .zero)) = .succ (.succ .zero) := rfl

end My
