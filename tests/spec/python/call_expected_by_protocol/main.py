from collections import OrderedDict, defaultdict
from typing import Callable

def zero() -> int: return 0
a: dict[str | None, list[Callable[[], int]]] = defaultdict(list, {None: [zero]})
b: dict[str | None, int] = defaultdict(int, {None: 1})
c: dict[str | None, int] = OrderedDict({None: 1})
d: dict[str, int] = defaultdict(int, {None: 1})  # ERROR
