from typing import Optional, Tuple, Type, Union


def f(n: Optional[int], a: Union[Tuple[int, int], Type[ValueError]]) -> object:
    value = {None: a, 1: a}[n]
    if value is ValueError:
        raise value
    return value
