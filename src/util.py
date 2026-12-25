from typing import Dict, Iterable, Iterator, Mapping, TypeVar

T = TypeVar("T")
U = TypeVar("U")


def flatten(args: Iterable[Iterable[T] | T]) -> Iterator[T]:
    for arg in args:
        if isinstance(arg, Iterable):
            yield from arg
        else:
            yield arg


def dict_union(args: Iterable[Mapping[T, U]]) -> Dict[T, U]:
    out: Dict[T, U] = {}
    for arg in args:
        out.update(arg)

    return out
