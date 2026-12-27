from typing import Iterable, List, Mapping, Set
from itertools import product

from src.util import flatten

TruthAssignment = Mapping[str, bool]


def are_consistent(assignments: Iterable[TruthAssignment]) -> bool:
    total_ass: TruthAssignment = {}

    for ass in assignments:
        for n in total_ass:
            if ass.get(n) != total_ass[n]:
                return False
        total_ass.update(ass)

    return True


def as_true_set(ass: TruthAssignment) -> Set[str]:
    return set(filter(ass.get, ass))


class BoolFormula:
    def simplify(self) -> BoolFormula:
        return self

    def simplify_fully(self) -> BoolFormula:
        out = self

        while True:
            new_out = out.simplify()
            if new_out == out:
                return out

            out = new_out

    def _cnf_step(self) -> BoolFormula:
        raise NotImplementedError("method not implemented by subclass")

    def to_cnf(self) -> BoolFormula:
        out = self

        while True:
            new_out = out.simplify_fully()._cnf_step()
            if new_out == out:
                return out.simplify_fully()

            out = new_out

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        raise NotImplementedError("method not implemented by subclass")

    def eval(self, ass: TruthAssignment) -> bool:
        raise NotImplementedError("method not implemented by subclass")

    def _collect_vars(self, add_to: Set[Var]):
        raise NotImplementedError("method not implemented by subclass")

    def vars(self) -> Set[Var]:
        out: Set[Var] = set()
        self._collect_vars(out)

        return out

    def precedence(self) -> int:
        raise NotImplementedError("method not implemented by subclass")

    def __len__(self):
        raise NotImplementedError("method not implemented by subclass")

    def __invert__(self):
        return Not(self)

    def __and__(self, other: BoolFormula | bool):
        if isinstance(other, bool):
            return self & from_bool(other)

        return And(self, other)

    def __or__(self, other: BoolFormula | bool):
        if isinstance(other, bool):
            return self | from_bool(other)
        return Or(self, other)

    def eq(self, other: BoolFormula | bool):
        if isinstance(other, bool):
            return self.eq(from_bool(other))

        return Equiv(self, other)

    def __rshift__(self, other: BoolFormula | bool):
        if isinstance(other, bool):
            return self >> from_bool(other)

        return Implies(self, other)

    def __inner_str__(self, outer: BoolFormula):
        """Formats this formula for use in another formatted formula"""

        out = str(self)
        if self.precedence() <= outer.precedence():
            out = "(" + out + ")"

        return out


class T(BoolFormula):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return self

    def _cnf_step(self) -> BoolFormula:
        return self

    def eval(self, ass: TruthAssignment) -> bool:
        return True

    def _collect_vars(self, add_to: Set[Var]):
        pass

    def precedence(self) -> int:
        return 99

    def __eq__(self, value: object) -> bool:
        return isinstance(value, T)

    def __len__(self):
        return 1

    def __str__(self) -> str:
        return "TRUE"

    def __repr__(self) -> str:
        return "T()"

    def __hash__(self) -> int:
        return hash(T)


class F(BoolFormula):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return self

    def _cnf_step(self) -> BoolFormula:
        return self

    def eval(self, ass: TruthAssignment) -> bool:
        return False

    def _collect_vars(self, add_to: Set[Var]):
        pass

    def precedence(self) -> int:
        return 99

    def __eq__(self, value: object) -> bool:
        return isinstance(value, F)

    def __len__(self):
        return 1

    def __str__(self) -> str:
        return "FALSE"

    def __repr__(self) -> str:
        return "F()"

    def __hash__(self) -> int:
        return hash(F)


def from_bool(b: bool):
    return T() if b else F()


class Var(BoolFormula):
    __match_args__ = ("name",)

    def __init__(self, name: str) -> None:
        super().__init__()

        self.name = name

    def _cnf_step(self) -> BoolFormula:
        return self

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        b = ass.get(self.name)
        if b is None:
            return self
        else:
            return T() if b else F()

    def eval(self, ass: TruthAssignment) -> bool:
        return ass.get(self.name, False)

    def _collect_vars(self, add_to: Set[Var]):
        return add_to.add(self)

    def precedence(self) -> int:
        return 99

    def __eq__(self, value: object) -> bool:
        return isinstance(value, Var) and value.name == self.name

    def __len__(self):
        return 1

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f"Var({repr(self.name)})"

    def __hash__(self) -> int:
        return hash(Var) ^ hash(self.name) << 1


class UnaryBoolOperation(BoolFormula):
    __match_args__ = ("operand",)

    def __init__(self, operand: BoolFormula) -> None:
        super().__init__()

        self.operand = operand

    def _collect_vars(self, add_to: Set[Var]):
        self.operand._collect_vars(add_to)

    def __len__(self):
        return 1 + len(self.operand)


class Not(UnaryBoolOperation):
    __match_args__ = ("operand",)

    def simplify(self) -> BoolFormula:
        match self.operand:
            case Not(f):
                return f
            case T():
                return F()
            case F():
                return T()
            case And(ops):
                return Or(map(Not, ops))
            case Or(ops):
                return And(map(Not, ops))
            case Implies(lhs, rhs):  # ~(lhs => rhs) <==> ~(~lhs | rhs) <==> lhs & ~rhs
                return lhs & ~rhs
            case Equiv(lhs, rhs):
                return lhs.eq(~rhs)

        return Not(self.operand.simplify())

    def _cnf_step(self) -> BoolFormula:
        op = self.operand.to_cnf()

        match op:
            case And(ops):  # ~(f_0 & ... & f_n) <==> ~f_0 | ... | ~f_n
                return Or(map(Not, ops))
            case Or(ops):  # ~(f_0 | ... | f_n) <==> ~f_0 & ... & ~f_n
                return And(map(Not, ops))
            case _:
                return Not(op)

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Not(self.operand.assign_vars(ass))

    def eval(self, ass: TruthAssignment) -> bool:
        return not self.operand.eval(ass)

    def precedence(self) -> int:
        return 4

    def __eq__(self, value: object) -> bool:
        return isinstance(value, Not) and value.operand == self.operand

    def __str__(self) -> str:
        return "~" + self.operand.__inner_str__(self)

    def __repr__(self) -> str:
        return f"Not({repr(self.operand)})"

    def __hash__(self) -> int:
        return hash(Not) ^ hash(self.operand) << 1


class BinaryBoolOperation(BoolFormula):
    __match_args__ = ("lhs_operand", "rhs_operand")

    def __init__(self, lhs_operand: BoolFormula, rhs_operand: BoolFormula) -> None:
        super().__init__()

        self.lhs_operand = lhs_operand
        self.rhs_operand = rhs_operand

    def _collect_vars(self, add_to: Set[Var]):
        self.lhs_operand._collect_vars(add_to)
        self.rhs_operand._collect_vars(add_to)

    def __len__(self):
        return 1 + len(self.lhs_operand) + len(self.rhs_operand)


class Implies(BinaryBoolOperation):
    __match_args__ = ("lhs_operand", "rhs_operand")

    def simplify(self) -> BoolFormula:
        lhs = self.lhs_operand.simplify()
        rhs = self.rhs_operand.simplify()

        if lhs == rhs:
            return T()

        match lhs, rhs:
            case F(), _:  # vacuous truth
                return T()
            case lhs, F():
                return ~lhs
            case _, T():  # always true
                return T()
            case T(), rhs:
                return rhs
            case Not(p), Not(q):  # ~p => ~q <==> q => p
                return q >> p
            case Not(p), rhs:  # ~p => rhs <==> ~~p | rhs <==> p | rhs
                return p | rhs
            case _:
                return lhs >> rhs

    def _cnf_step(self) -> BoolFormula:
        lhs = self.lhs_operand.to_cnf()
        rhs = self.rhs_operand.to_cnf()

        return ~lhs | rhs

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return self.lhs_operand.assign_vars(ass) >> self.rhs_operand.assign_vars(ass)

    def eval(self, ass: TruthAssignment) -> bool:
        return not self.lhs_operand.eval(ass) or self.rhs_operand.eval(ass)

    def precedence(self) -> int:
        return 1

    def __eq__(self, value: object) -> bool:
        return (
            isinstance(value, Implies)
            and value.lhs_operand == self.lhs_operand
            and value.rhs_operand == self.rhs_operand
        )

    def __str__(self) -> str:
        return self.lhs_operand.__inner_str__(self) + " => " + self.rhs_operand.__inner_str__(self)

    def __repr__(self) -> str:
        return f"Implies({repr(self.lhs_operand)}, {repr(self.rhs_operand)})"

    def __hash__(self) -> int:
        return hash(Implies) ^ hash(self.lhs_operand) << 1 ^ hash(self.rhs_operand) << 2


class Equiv(BinaryBoolOperation):
    __match_args__ = ("lhs_operand", "rhs_operand")

    def simplify(self) -> BoolFormula:
        lhs = self.lhs_operand.simplify()
        rhs = self.rhs_operand.simplify()

        if lhs == rhs:
            return T()
        elif Not(lhs) == rhs or lhs == Not(rhs):
            return F()

        match lhs, rhs:
            case lhs, T():
                return lhs
            case T(), rhs:
                return rhs
            case lhs, F():
                return ~lhs
            case F(), rhs:
                return ~rhs
            case _:
                return lhs.eq(rhs)

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Equiv(self.lhs_operand.assign_vars(ass), self.rhs_operand.assign_vars(ass))

    def _cnf_step(self) -> BoolFormula:
        lhs = self.lhs_operand.to_cnf()
        rhs = self.rhs_operand.to_cnf()

        return (lhs >> rhs) & (rhs >> lhs)

    def eval(self, ass: TruthAssignment) -> bool:
        return self.lhs_operand.eval(ass) == self.rhs_operand.eval(ass)

    def precedence(self) -> int:
        return 0

    def __eq__(self, value: object) -> bool:
        return (
            isinstance(value, Equiv) and value.lhs_operand == self.lhs_operand and value.rhs_operand == self.rhs_operand
        )

    def __str__(self) -> str:
        return self.lhs_operand.__inner_str__(self) + "  <=>  " + self.rhs_operand.__inner_str__(self)

    def __repr__(self) -> str:
        return f"Equiv({repr(self.lhs_operand)}, {repr(self.rhs_operand)})"

    def __hash__(self) -> int:
        return hash(Equiv) ^ hash(self.lhs_operand) << 1 ^ hash(self.rhs_operand) << 2


class CommutativeBoolOperation(BoolFormula):
    __match_args__ = ("operands",)

    def __init__(self, *operands: BoolFormula | Iterable[BoolFormula]) -> None:
        super().__init__()

        self.operands = tuple(sorted(flatten(operands), key=hash))
        assert len(self.operands) >= 2

    def _collect_vars(self, add_to: Set[Var]):
        for op in self.operands:
            op._collect_vars(add_to)

    def __len__(self):
        return 1 + sum(map(len, self.operands))


class And(CommutativeBoolOperation):
    __match_args__ = ("operands",)

    def simplify(self) -> BoolFormula:
        operands: Set[BoolFormula] = set()

        for o in self.operands:
            o = o.simplify()

            match o:
                case T():
                    pass
                case F():
                    return F()
                case And(ops):
                    operands.update(ops)
                case Or(ops) if any(op in self.operands for op in ops):
                    pass
                case _:
                    operands.add(o)

            not_o = Not(o).simplify()
            if not_o in operands:
                return F()

        if len(operands) == 0:
            return T()
        elif len(operands) == 1:
            return operands.pop()
        else:
            return And(operands)

    def _cnf_step(self) -> BoolFormula:
        clauses: List[BoolFormula] = []
        for o in self.operands:
            cnf = o.to_cnf()
            if isinstance(cnf, And):
                clauses.extend(cnf.operands)
            else:
                clauses.append(cnf)

        return clauses[0] if len(clauses) == 1 else And(clauses)

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return And(o.assign_vars(ass) for o in self.operands)

    def eval(self, ass: TruthAssignment) -> bool:
        return all(op.eval(ass) for op in self.operands)

    def precedence(self) -> int:
        return 2

    def __eq__(self, value: object) -> bool:
        return isinstance(value, And) and value.operands == self.operands

    def __str__(self) -> str:
        return " & ".join(o.__inner_str__(self) for o in self.operands)

    def __repr__(self) -> str:
        return f"And({repr(self.operands)})"

    def __hash__(self) -> int:
        return hash(And) ^ hash(self.operands) << 1


class Or(CommutativeBoolOperation):
    __match_args__ = ("operands",)

    def simplify(self) -> BoolFormula:
        operands: Set[BoolFormula] = set()

        for o in self.operands:
            o = o.simplify()

            match o:
                case T():
                    return T()
                case F():
                    pass
                case Or(ops):
                    operands.update(ops)
                case And(ops) if any(op in self.operands for op in ops):
                    pass
                case _:
                    operands.add(o)

            not_o = Not(o).simplify()
            if not_o in operands:
                return T()

        if len(operands) == 0:
            return F()
        elif len(operands) == 1:
            return operands.pop()
        else:
            return Or(operands)

    def _cnf_step(self) -> BoolFormula:
        ops = [o.to_cnf() for o in self.operands]
        conjunct_lists = [list(op.operands) if isinstance(op, And) else [op] for op in ops]

        clauses: List[BoolFormula] = []
        for combo in product(*conjunct_lists):
            disjuncts: List[BoolFormula] = []
            for item in combo:
                if isinstance(item, Or):
                    disjuncts.extend(item.operands)
                else:
                    disjuncts.append(item)
            clauses.append(Or(disjuncts) if len(disjuncts) > 1 else disjuncts[0])

        return And(clauses) if len(clauses) > 1 else clauses[0]

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Or(map(lambda o: o.assign_vars(ass), self.operands))

    def eval(self, ass: TruthAssignment) -> bool:
        return any(op.eval(ass) for op in self.operands)

    def precedence(self) -> int:
        return 2

    def __eq__(self, value: object) -> bool:
        return isinstance(value, Or) and value.operands == self.operands

    def __str__(self) -> str:
        return " | ".join(o.__inner_str__(self) for o in self.operands)

    def __repr__(self) -> str:
        return f"Or({repr(self.operands)})"

    def __hash__(self) -> int:
        return hash(Or) ^ hash(self.operands) << 1
