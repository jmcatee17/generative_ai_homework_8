"""What an SMT solver does, in four small steps (Z3).

Run:  pip install z3-solver && python smt_steps.py
Expected output is shown in the comments next to each step.
"""
from z3 import And, Bools, If, Ints, Not, Or, Solver

# 1. SAT: true/false variables only. Find an assignment, or prove none exists.
a, b, c = Bools("a b c")
s = Solver()
s.add(Or(a, b), Or(Not(a), c), Or(Not(b), Not(c)))
print("1.", s.check(), s.model())            # sat, e.g. [a = False, b = True, c = False]

s = Solver()
s.add(a, Not(a))
print("  ", s.check())                       # unsat: no assignment can work

# 2. SMT: the atoms are now arithmetic facts, not bare true/false variables.
#    Skeleton seen by the SAT core:   p and (q or r)
#    with p: x > 5,  q: x < 3,  r: y == 1.
#    The arithmetic solver rules out p and q together, so the answer uses r.
x, y = Ints("x y")
s = Solver()
s.add(x > 5, Or(x < 3, y == 1))
print("2.", s.check(), s.model())            # sat, e.g. [y = 1, x = 6]

# 3. Proving by refutation: to prove "body implies post" for ALL x and y,
#    ask whether "body and NOT post" has ANY solution.
#    This is what Dafny asks about Abs.dfy.
body = If(x < 0, y == -x, y == x)            # what the code does
post = And(y >= 0, Or(y == x, y == -x))      # what the contract promises
s = Solver()
s.add(body, Not(post))
print("3.", s.check())                       # unsat: no input breaks the contract

# 4. The broken version (AbsBroken.dfy): the body is just  y := x.
s = Solver()
s.add(y == x, Not(post))
print("4.", s.check(), s.model())            # sat, e.g. [y = -1, x = -1]
