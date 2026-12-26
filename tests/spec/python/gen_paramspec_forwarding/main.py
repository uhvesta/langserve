# generics ParamSpec components: args and kwargs must be forwarded together
from typing import Callable


def run[**P](f: Callable[P, int], *args: P.args, **kwargs: P.kwargs) -> int:
    f(*args, **kwargs)
    f(*args)  # ERROR kwargs missing
    return f(*args, **kwargs)


def add(a: int, b: int) -> int:
    return a + b


run(add, 1, 2)
run(add, a=1, b=2)
run(add, 1)  # ERROR missing b
run(add, 1, "2")  # ERROR str for int
