# Homework 8-2 (Extra Credit): Integer Square Root with the Repair Loop

## 1. Method
`IntSqrt(n)` returns the integer square root of `n`, which is the largest `r` with `r*r <= n`. The loop counts `r` upward.

## 2. Spec (`IntSqrt_spec.dfy`)
```dafny
method IntSqrt(n: int) returns (r: int)
  requires n >= 0
  ensures r >= 0
  ensures r * r <= n < (r + 1) * (r + 1)
```
Command used (run from `lecture-code/part3_verifiers`, with Dafny 4.11.0):
`python repair_loop.py --spec ../../ExtraCredit_8-2/IntSqrt_spec.dfy --model openrouter/auto`

**Result: VERIFIED in 1 round.** The model's body:
```dafny
{
  r := 0;
  while (r + 1) * (r + 1) <= n
    invariant r >= 0
    invariant r * r <= n
    decreases n - r
  {
    r := r + 1;
  }
}
```
Dafny's output: `Dafny program verifier finished with 1 verified, 0 errors`. The model used `decreases n - r` as its termination measure. `IntSqrt_verified.dfy` uses `decreases n - r*r`. Both verify.

## 3. Critique
For every `n >= 0`, these postconditions allow exactly one output. That means no wrong body can verify against this spec. But the spec still leaves a lot unsaid:

- **Speed.** It says nothing about how fast the method runs. The linear loop takes about √n steps (around 1,000,000 steps when n = 10¹²), and it verifies just as well as an O(log n) binary search.
- **Machine integers.** It uses Dafny's unbounded mathematical `int`. It says nothing about the overflow that `(r+1)*(r+1)` would cause with 32- or 64-bit integers once the code is compiled.
- **Negative inputs.** The requirement `n >= 0` moves all the work to the caller. The spec does not say what should happen for a negative `n`.
- **Only the final result.** It describes the return value and nothing else. Side effects and intermediate behavior are never mentioned.

**How fragile is it?** Remove one conjunct and the spec breaks badly. With only `ensures r*r <= n`, the clearly wrong body `r := 0` verifies (`WeakSpec_WrongBody.dfy`), and `IntSqrt(100)` returns 0. The upper bound `n < (r+1)*(r+1)` is the only thing that forces `r` to be the *largest* such value. A verifier only proves what you asked for. It cannot tell you what you forgot to ask for.
