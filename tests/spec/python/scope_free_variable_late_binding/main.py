# executionmodel 4.2: free variables may be bound later in the enclosing scope
from typing import Callable


def outer() -> Callable[[], int]:
    def inner() -> int:
        return later + helper()

    later = 2
    return inner


def helper() -> int:
    return module_late


module_late = 3
outer()() + 1
outer()().upper()  # ERROR int has no upper
