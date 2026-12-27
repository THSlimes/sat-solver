from typing import Dict, Iterable, Iterator, List, Mapping, Set, Tuple, TypeVar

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


def include_exclude_subsets(args: Iterable[T], at_least_one=False) -> Iterator[Tuple[List[T], List[T]]]:
    args = tuple(args)
    for i in range(int(at_least_one), 1 << len(args)):
        included: List[T] = []
        excluded: List[T] = []

        for arg in args:
            ie = included if i & 1 else excluded
            ie.append(arg)
            i >>= 1

        yield included, excluded
