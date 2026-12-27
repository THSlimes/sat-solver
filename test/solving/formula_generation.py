from random import choice, random
from typing import Callable, Iterable, List, Tuple, TypeVar

from src.model.bool_formula import F, BoolFormula, T, Var

E = TypeVar("E")


def pick_weighted_random(choices: Iterable[Tuple[E, float]]) -> E:
    choices = tuple(choices)
    r = random() * sum(w for (_, w) in choices)

    for c, w in choices:
        if r <= w:
            return c
        r -= w

    return choices[-1][0]  # failsafe


FLAT_CHOICES: Tuple[Tuple[Callable[[List[Var]], BoolFormula], int], ...] = (
    (lambda _: T(), 1),
    (lambda _: F(), 1),
    (lambda vs: choice(vs), 8),
)

NESTED_CHOICES: Tuple[Tuple[Callable[[int, List[Var]], BoolFormula], int], ...] = (
    (lambda d, vs: ~gen_rand_formula(d - 1, vs), 1),
    (lambda d, vs: gen_rand_formula(d - 1, vs) & gen_rand_formula(d - 1, vs), 1),
    (lambda d, vs: gen_rand_formula(d - 1, vs) | gen_rand_formula(d - 1, vs), 1),
    (lambda d, vs: gen_rand_formula(d - 1, vs) >> gen_rand_formula(d - 1, vs), 1),
    (lambda d, vs: gen_rand_formula(d - 1, vs).eq(gen_rand_formula(d - 1, vs)), 1),
)

VARS = [
    Var("a"),
    Var("b"),
    Var("c"),
    Var("d"),
    Var("e"),
    Var("f"),
    Var("g"),
    Var("h"),
    Var("i"),
    Var("j"),
]


def gen_rand_formula(depth: int, vars: List[Var] = VARS) -> BoolFormula:
    if depth <= 1:
        return pick_weighted_random(FLAT_CHOICES)(vars)
    else:
        return pick_weighted_random(NESTED_CHOICES)(depth, vars)
