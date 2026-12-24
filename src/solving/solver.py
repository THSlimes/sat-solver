from typing import Iterator, List, Set, Tuple

from model.bool_formula import And, BoolFormula, Not, Or, TruthAssignment, Var


class Solver:
    def solve(self, f: BoolFormula) -> TruthAssignment | None:
        raise NotImplementedError("method not implemented by subclass")

    def _all_assignments(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        f_vars = tuple(f.vars())

        for i in range(0, 1 << len(f_vars)):
            out: TruthAssignment = {}
            for j in range(len(f_vars)):
                b = (i >> j) & 1
                out[f_vars[j].name] = bool(b)

            yield out


class NaiveSolver(Solver):
    def solve(self, f: BoolFormula) -> TruthAssignment | None:
        f = f.to_cnf()

        match f:
            case Var(n):
                return {n: True}
            case Not(Var(n)):
                return {n: False}
            case Or(ops):
                return self.solve(ops[0])
            case _:
                # brute-force strategy
                for ass in self._all_assignments(f):
                    if f.eval(ass):
                        return ass

        return None


class SmartSolver(Solver):
    def _solve_clause_group(self, clauses: Set[BoolFormula]) -> TruthAssignment | None:
        if len(clauses) == 1:
            return self.solve(clauses.pop())

        return NaiveSolver().solve(And(clauses))

    def solve(self, f: BoolFormula) -> TruthAssignment | None:
        f = f.to_cnf()

        match f:
            case Var(n):
                return {n: True}
            case Not(Var(n)):
                return {n: False}
            case Or(ops):
                return self.solve(ops[0])
            case And(ops):
                groups: List[Tuple[Set[Var], Set[BoolFormula]]] = []

                for op in ops:
                    op_vars = set(op.vars())

                    found = False
                    for g_vars, g_formulas in groups:
                        if op_vars.intersection(g_vars):
                            g_vars.update(op_vars)
                            g_formulas.add(op)
                            found = True

                    if not found:
                        groups.append((op_vars, {op}))

                total_ass: TruthAssignment = {}
                for g_vars, g_formulas in groups:
                    g_ass = self._solve_clause_group(g_formulas)
                    if g_ass is None:
                        return None  # at least one group is unsatisfiable

                    total_ass.update(g_ass)

                return total_ass
