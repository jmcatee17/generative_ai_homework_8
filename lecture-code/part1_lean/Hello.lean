-- Run: paste this file into https://live.lean-lang.org (no install needed).
-- Expected: the #eval line shows "Hello, world!"; no errors.
-- Lean is a programming language...
def main : IO Unit :=
  IO.println "Hello, world!"

#eval "Hello, " ++ "world!"     -- evaluates an expression: "Hello, world!"

-- ...and a proof assistant. The "hello world" of proofs:
example : 1 + 1 = 2 := rfl      -- rfl = "compute both sides and compare"

-- A named theorem. Read it as:  theorem NAME (INPUTS) : STATEMENT := PROOF
theorem add_zero' (n : Nat) : n + 0 = n := rfl
