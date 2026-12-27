from typing import Callable

def keep[**P, T](fn: Callable[P, T]) -> Callable[P, T]:
    callback = fn
#   ^ type: (*P) -> T
    return callback
