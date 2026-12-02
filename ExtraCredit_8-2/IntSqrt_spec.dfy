// Homework 8-2 (Extra Credit): spec only -- signature, requires, ensures.
// Pass this file to the course's repair loop, e.g.:
//   python repair_loop.py --spec IntSqrt_spec.dfy
// The loop asks the LLM for a body + loop invariant, runs Dafny,
// and feeds verifier errors back until it verifies.

method IntSqrt(n: int) returns (r: int)
  requires n >= 0
  ensures r >= 0
  ensures r * r <= n < (r + 1) * (r + 1)
