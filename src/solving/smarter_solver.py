from src.model.bool_formula import F, T, And, BoolFormula, Equiv, Implies, Not, Or, TruthAssignment, Var
from src.solving.solver import Solver
from src.util import include_exclude_subsets


from typing import Iterator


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
