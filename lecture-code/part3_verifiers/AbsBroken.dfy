// Run:  dafny verify AbsBroken.dfy
// Expected: Error: a postcondition could not be proved on this return path
// The same promises, with a body that forgets negative numbers.
// Dafny rejects it without running a single test.
method Abs(x: int) returns (y: int)
  ensures y >= 0
  ensures y == x || y == -x
{
  y := x;
}
