from src.model.bool_formula import And, BoolFormula, TruthAssignment, Var
from src.solving.naive_solver import NaiveSolver
from src.util import dict_union


from itertools import product
from typing import Iterator, List, Set, Tuple


class SmartSolver(NaiveSolver):
    def _rec(self, clauses: List[BoolFormula], given: TruthAssignment) -> Iterator[TruthAssignment]:
        clauses = [c.assign_vars(given) for c in clauses]

        if len(clauses) == 1:
            yield from super().solutions(clauses[0])
        else:
            fst, rest = clauses[0], clauses[1:]
            for fst_ass in super().solutions(fst):
                for rest_ass in self._rec(rest, {**given, **fst_ass}):
                    yield {**fst_ass, **rest_ass}

    def _clause_group_solutions(self, clauses: List[BoolFormula]) -> Iterator[TruthAssignment]:
        clauses.sort(key=len)
        yield from self._rec(clauses, {})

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
