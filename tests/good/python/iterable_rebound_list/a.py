from typing import Any, Iterable


def f(value: Iterable[Any]) -> str:
    value = list(value)
    for i, item in enumerate(value):
        value[i] = str(item)
    return "".join(value)
