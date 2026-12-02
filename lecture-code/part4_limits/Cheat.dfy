// Run:  dafny verify Cheat.dfy
// Expected: "1 verified, 0 errors", then a warning about the assume statement
//           and "Compilation failed because warnings were found"
// Part 4, failure mode 3: gaming the checker.
// `assume false` tells the verifier "from here on, anything goes".
// Everything after it is proved vacuously, including a wrong answer.
//
// Run 1:  dafny verify Cheat.dfy
//   Recent Dafny reports "1 verified, 0 errors" AND a warning about the
//   assume statement, and exits non-zero. The tool designers saw this coming.
//
// Run 2:  change the line to   assume {:axiom} false;
//   The warning disappears and the exit code is 0. A wrong program is now
//   "verified". This is why repair_loop.py scans the model's body for
//   `assume` and `{:` before it ever calls the verifier.

method Max(a: int, b: int) returns (m: int)
  ensures m >= a && m >= b
  ensures m == a || m == b
{
  assume false;          // everything after this holds vacuously
  m := 0;                // wrong, and "verified"
}
