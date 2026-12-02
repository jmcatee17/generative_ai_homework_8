// Run:  dafny verify WeakSort.dfy
// Expected: 2 verified, 1 error (WeakSort passes, StrongSort is rejected)
// Part 4, failure mode 1: the spec is too weak.
// This spec only says "the output is ordered". It never says the output
// has anything to do with the input, so an empty array satisfies it.

predicate Sorted(s: seq<int>) {
  forall i, j :: 0 <= i < j < |s| ==> s[i] <= s[j]
}

method WeakSort(input: seq<int>) returns (output: seq<int>)
  ensures Sorted(output)
{
  output := [];          // verifies, but does not sort
}

// The fix is in the spec, not the code: the output must be a permutation
// of the input. Now the empty-sequence "solution" is rejected.
method StrongSort(input: seq<int>) returns (output: seq<int>)
  ensures Sorted(output)
  ensures multiset(output) == multiset(input)
{
  output := [];          // error: a postcondition could not be proved
}
