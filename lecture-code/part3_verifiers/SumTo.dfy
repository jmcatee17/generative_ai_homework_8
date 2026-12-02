// Run:  dafny verify SumTo.dfy
// Expected: Dafny program verifier finished with 2 verified, 0 errors
// The "hello world" of loop invariants.
// An invariant is a fact that is true before the loop, and stays true
// after every iteration. It is how you tell the verifier what the loop
// has achieved so far.
method SumTo(n: nat) returns (s: nat)
  ensures s == n * (n + 1) / 2
{
  s := 0;
  var i := 0;
  while i < n
    invariant 0 <= i <= n
    invariant s == i * (i + 1) / 2
  {
    i := i + 1;
    s := s + i;
  }
}
