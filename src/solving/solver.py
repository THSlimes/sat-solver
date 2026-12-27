from typing import Iterator

from src.model.bool_formula import BoolFormula, TruthAssignment


class Solver:
    def solutions(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        raise NotImplementedError("method not implemented by subclass")

    def solve(self, f: BoolFormula) -> TruthAssignment | None:
        try:
            return next(self.solutions(f))
        except:
            return None

    def _all_assignments(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        f_vars = tuple(f.vars())

        for i in range(0, 1 << len(f_vars)):
            out: TruthAssignment = {}
            for j in range(len(f_vars)):
                b = (i >> j) & 1
                out[f_vars[j].name] = bool(b)

            yield out
