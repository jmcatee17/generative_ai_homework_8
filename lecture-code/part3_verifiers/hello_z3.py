"""Hello world for an SMT solver (Z3).

Run:  pip install z3-solver && python hello_z3.py
Expected: [y = 3, x = 7] / no solution / proved / counterexample [x = 0]

You state constraints. The solver either finds values that satisfy them,
or tells you that no such values exist."""
from z3 import And, Implies, Ints, prove, solve

x, y = Ints("x y")

# 1. Solve: find integers that make both equations true.
solve(x + y == 10, x - y == 4)

# 2. No solution exists: the solver says so, with certainty.
solve(x > 5, x < 3)

# 3. Prove: "for ALL integers x and y". Z3 looks for a counterexample
#    and reports "proved" when there is none.
prove(Implies(And(x > 0, y > 0), x + y > 0))

# 4. A false claim: the solver hands back a counterexample.
prove(2 * x > x)
