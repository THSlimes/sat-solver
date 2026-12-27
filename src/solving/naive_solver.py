from src.model.bool_formula import F, T, BoolFormula, Not, Or, TruthAssignment, Var
from src.solving.solver import Solver


from itertools import combinations
from typing import Iterator


class NaiveSolver(Solver):
    def solutions(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        f = f.to_cnf()

        match f:
            case T():
                yield {}
            case F():
                yield from ()
            case Var(n):
                yield {n: True}
            case Not(Var(n)):
                yield {n: False}
            case Or(ops):
                for i in range(1, len(ops) + 1):
                    for comb in combinations(ops, i):
                        out = {}
                        for op in comb:
                            op_ass = self.solve(op)
                            assert op_ass is not None
                            out.update(op_ass)

                        yield out
            case _:
                # brute-force strategy
                for ass in self._all_assignments(f):
                    if f.eval(ass):
                        yield ass
