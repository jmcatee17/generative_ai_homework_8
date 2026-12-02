// Critique demo: a WEAKER spec (only the lower bound) that a wrong body satisfies.
// This verifies in Dafny, yet IntSqrt(100) returns 0 instead of 10.

method IntSqrtWeak(n: int) returns (r: int)
  requires n >= 0
  ensures r >= 0
  ensures r * r <= n      // missing: n < (r + 1) * (r + 1)
{
  r := 0;                 // wrong, but every postcondition holds
}
