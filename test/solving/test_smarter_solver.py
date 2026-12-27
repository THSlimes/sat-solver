import unittest

from src.solving.smarter_solver import SmarterSolver
from test.solving.formula_generation import gen_rand_formula


class SmarterSolverTest(unittest.TestCase):
    def __init__(self, methodName: str = "runTest") -> None:
        super().__init__(methodName)
        self.solver = SmarterSolver()

    def test_solutions(self):
        for d in range(1, 5):
            for i in range(0, 200):
                f = gen_rand_formula(d).simplify_fully()
                for ass in self.solver.solutions(f):
                    self.assertTrue(f.eval(ass))

    def test_counterexamples(self):
        for d in range(1, 5):
            for i in range(0, 200):
                f = gen_rand_formula(d).simplify_fully()
                for ass in self.solver.counterexamples(f):
                    self.assertFalse(f.eval(ass))


if __name__ == "__main__":
    unittest.main()
