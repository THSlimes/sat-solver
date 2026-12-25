from typing import Iterator, List, Set, Tuple
from itertools import combinations, product

from model.bool_formula import F, T, And, BoolFormula, Not, Or, TruthAssignment, Var
from util import dict_union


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


class SmartSolver(NaiveSolver):
    def _a(self, clauses: List[BoolFormula], given: TruthAssignment) -> Iterator[TruthAssignment]:
        clauses = [c.assign_vars(given) for c in clauses]

        if len(clauses) == 1:
            yield from super().solutions(clauses[0])
        else:
            fst, rest = clauses[0], clauses[1:]
            for fst_ass in super().solutions(fst):
                for rest_ass in self._a(rest, {**given, **fst_ass}):
                    yield {**fst_ass, **rest_ass}

    def _clause_group_solutions(self, clauses: List[BoolFormula]) -> Iterator[TruthAssignment]:
        clauses.sort(key=len)
        yield from self._a(clauses, {})

    def solutions(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        f = f.to_cnf()

        match f:
            case And(ops):
                groups: List[Tuple[Set[Var], List[BoolFormula]]] = []

                for op in ops:
                    op_vars = set(op.vars())

                    found = False
                    for g_vars, g_formulas in groups:
                        if op_vars.intersection(g_vars):
                            g_vars.update(op_vars)
                            g_formulas.append(op)
                            found = True

                    if not found:
                        groups.append((op_vars, [op]))

                for groups_ass in product(*(self._clause_group_solutions(g_formulas) for _, g_formulas in groups)):
                    yield dict_union(groups_ass)
            case _:
                yield from super().solutions(f)
