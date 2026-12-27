from typing import Iterator, List, Set, Tuple
from itertools import combinations, product

from model.bool_formula import F, T, And, BoolFormula, Equiv, Implies, Not, Or, TruthAssignment, Var
from util import dict_union, include_exclude_subsets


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


class SmarterSolver(Solver):
    def counterexamples(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        f = f.simplify_fully()

        match f:
            case T():  # T cannot be false
                return
            case F():
                yield {}
            case Var(n):
                yield {n: False}
            case Not(op):  # ~f is false when f is true
                yield from self.solutions(op)
            case And(ops):  # ~(f_0 & ... & f_n) is equiv. to ~f_0 | ... | ~f_n
                yield from self.solutions(Or(map(Not, ops)))
            case Or(ops):  # ~(f_0 | ... | f_n) is equiv. to ~f_0 & ... & ~f_n
                yield from self.solutions(And(map(Not, ops)))
            case Implies(lhs, rhs):  # ~(lhs => rhs) is equiv. to lhs & ~rhs
                # lhs true and rhs false
                for lhs_ass in self.solutions(lhs):
                    for rhs_ass in self.counterexamples(rhs.assign_vars(lhs_ass)):
                        yield {**lhs_ass, **rhs_ass}
            case Equiv(lhs, rhs):
                # use (lhs <=> rhs) is equiv. to (lhs => rhs) & (rhs => lhs)
                yield from self.counterexamples(lhs >> rhs)
                yield from self.counterexamples(rhs >> lhs)

    def solutions(self, f: BoolFormula) -> Iterator[TruthAssignment]:
        f = f.simplify_fully()

        match f:
            case T():
                yield {}
            case F():  # F cannot be true
                return
            case Var(n):
                yield {n: True}
            case Not(op):  # ~f is true if f is false
                yield from self.counterexamples(op)
            case And(ops):  # f_0 & ... & f_n is true when f_0, ..., f_n are all true
                fst, rest = ops[0], ops[1:]
                for fst_ass in self.solutions(fst):
                    rest_conj = rest[0] if len(rest) == 1 else And(rest)
                    for rest_ass in self.solutions(rest_conj.assign_vars(fst_ass)):
                        yield {**fst_ass, **rest_ass}
            case Or(ops):
                for true_ops, false_ops in include_exclude_subsets(ops, at_least_one=True):
                    true_conj = true_ops[0] if len(true_ops) == 1 else And(true_ops)
                    false_neg_conj = (
                        T()
                        if len(false_ops) == 0
                        else ~false_ops[0] if len(false_ops) == 1 else And(map(Not, false_ops))
                    )
                    yield from self.solutions(true_conj & false_neg_conj)
            case Implies(lhs, rhs):
                # use lhs => rhs is equiv. to ~lhs | rhs
                yield from self.solutions(~lhs | rhs)
            case Equiv(lhs, rhs):
                # lhs and rhs are true
                for lhs_ass in self.solutions(lhs):
                    for rhs_ass in self.solutions(rhs.assign_vars(lhs_ass)):
                        yield {**lhs_ass, **rhs_ass}

                # lhs and rhs are false
                for lhs_ass in self.counterexamples(lhs):
                    for rhs_ass in self.counterexamples(rhs.assign_vars(lhs_ass)):
                        yield {**lhs_ass, **rhs_ass}
