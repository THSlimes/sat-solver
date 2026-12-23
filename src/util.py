from typing import Iterable, Iterator, TypeVar

T = TypeVar("T")


def flatten(args: Iterable[Iterable[T] | T]) -> Iterator[T]:
    for arg in args:
        if isinstance(arg, Iterable):
            yield from arg
        else:
            yield arg
