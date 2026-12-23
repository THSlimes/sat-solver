from dataclasses import dataclass
from typing import Mapping, Tuple

TruthAssignment = Mapping[str, bool]


@dataclass(frozen=True)
class BoolFormula:
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        raise NotImplementedError("method not implemented by subclass")

    def __len__(self):
        raise NotImplementedError("method not implemented by subclass")

    def __invert__(self):
        return Not(self)

    def __and__(self, other: BoolFormula):
        return And((self, other))

    def __or__(self, other: BoolFormula):
        return Or((self, other))

    def eq(self, other: BoolFormula):
        return Equiv(self, other)

    def __rshift__(self, other: BoolFormula):
        return Implies(self, other)

    def __inner_str__(self):
        """Formats this formula for use in another formatted formula"""
        raise NotImplementedError("method not implemented by subclass")


@dataclass(frozen=True)
class T(BoolFormula):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return self

    def __len__(self):
        return 1

    def __str__(self) -> str:
        return "TRUE"

    def __inner_str__(self):
        return str(self)

    def __repr__(self) -> str:
        return "T()"

    def __hash__(self) -> int:
        return hash(T)


@dataclass(frozen=True)
class F(BoolFormula):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return self

    def __len__(self):
        return 1

    def __str__(self) -> str:
        return "FALSE"

    def __inner_str__(self):
        return str(self)

    def __repr__(self) -> str:
        return "F()"

    def __hash__(self) -> int:
        return hash(F)


@dataclass(frozen=True)
class Var(BoolFormula):
    name: str

    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return T() if ass[self.name] else F()

    def __len__(self):
        return 1

    def __str__(self) -> str:
        return self.name

    def __inner_str__(self):
        return str(self)

    def __repr__(self) -> str:
        return f"Var({repr(self.name)})"

    def __hash__(self) -> int:
        return hash(Var) ^ hash(self.name) << 1


@dataclass(frozen=True)
class UnaryBoolOperation(BoolFormula):
    operand: BoolFormula

    def __len__(self):
        return 1 + len(self.operand)

    def __inner_str__(self):
        return f"({str(self)})"


@dataclass(frozen=True)
class Not(UnaryBoolOperation):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Not(self.operand.assign_vars(ass))

    def __str__(self) -> str:
        return f"!{self.operand.__inner_str__()}"

    def __repr__(self) -> str:
        return f"Not({repr(self.operand)})"

    def __hash__(self) -> int:
        return hash(Not) ^ hash(self.operand) << 1


@dataclass(frozen=True)
class BinaryBoolOperation(BoolFormula):
    lhs_operand: BoolFormula
    rhs_operand: BoolFormula

    def __inner_str__(self):
        return f"({str(self)})"

    def __len__(self):
        return 1 + len(self.lhs_operand) + len(self.rhs_operand)


@dataclass(frozen=True)
class Implies(BinaryBoolOperation):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Implies(self.lhs_operand.assign_vars(ass), self.rhs_operand.assign_vars(ass))

    def __str__(self) -> str:
        return f"{self.lhs_operand.__inner_str__()} => {self.rhs_operand.__inner_str__()}"

    def __repr__(self) -> str:
        return f"Implies({repr(self.lhs_operand)}, {repr(self.rhs_operand)})"

    def __hash__(self) -> int:
        return hash(Implies) ^ hash(self.lhs_operand) << 1 ^ hash(self.rhs_operand) << 2


@dataclass(frozen=True)
class Equiv(BinaryBoolOperation):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Equiv(self.lhs_operand.assign_vars(ass), self.rhs_operand.assign_vars(ass))

    def __str__(self) -> str:
        return f"{self.lhs_operand.__inner_str__()} <=> {self.rhs_operand.__inner_str__()}"

    def __repr__(self) -> str:
        return f"Equiv({repr(self.lhs_operand)}, {repr(self.rhs_operand)})"

    def __hash__(self) -> int:
        return hash(Equiv) ^ hash(self.lhs_operand) << 1 ^ hash(self.rhs_operand) << 2


@dataclass(frozen=True)
class BoolOperation(BoolFormula):
    operands: Tuple[BoolFormula, ...]

    def __post_init__(self):
        assert len(self.operands) >= 2

    def __inner_str__(self):
        return f"({str(self)})"

    def __len__(self):
        return 1 + sum(map(len, self.operands))


@dataclass(frozen=True)
class And(BoolOperation):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return And(tuple(map(lambda o: o.assign_vars(ass), self.operands)))

    def __str__(self) -> str:
        return " & ".join(map(lambda o: o.__inner_str__(), self.operands))

    def __repr__(self) -> str:
        return f"And({repr(self.operands)})"

    def __hash__(self) -> int:
        return hash(And) ^ hash(self.operands) << 1


@dataclass(frozen=True)
class Or(BoolOperation):
    def assign_vars(self, ass: TruthAssignment) -> BoolFormula:
        return Or(tuple(map(lambda o: o.assign_vars(ass), self.operands)))

    def __str__(self) -> str:
        return " | ".join(map(lambda o: o.__inner_str__(), self.operands))

    def __repr__(self) -> str:
        return f"Or({repr(self.operands)})"

    def __hash__(self) -> int:
        return hash(Or) ^ hash(self.operands) << 1
