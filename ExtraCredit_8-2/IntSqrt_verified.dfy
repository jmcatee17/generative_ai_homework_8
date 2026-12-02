// Expected end state of the repair loop: the same spec plus a body
// and the loop invariant / termination measure Dafny needs.

method IntSqrt(n: int) returns (r: int)
  requires n >= 0
  ensures r >= 0
  ensures r * r <= n < (r + 1) * (r + 1)
{
  r := 0;
  while (r + 1) * (r + 1) <= n
    invariant r >= 0
    invariant r * r <= n
    decreases n - r * r
  {
    r := r + 1;
  }
  // On exit: loop guard is false, so n < (r+1)*(r+1); invariant gives r*r <= n.
}
