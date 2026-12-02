// Run:  dafny verify Abs.dfy
// Expected: Dafny program verifier finished with 1 verified, 0 errors
// ...with a verifier built in. The "hello world" of verified code:
// `ensures` lines are promises about the result. Dafny proves them for
// EVERY possible input before the program is allowed to run.
method Abs(x: int) returns (y: int)
  ensures y >= 0
  ensures y == x || y == -x
{
  if x < 0 { y := -x; } else { y := x; }
}
