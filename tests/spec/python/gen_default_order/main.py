# generics default ordering: a non-default parameter cannot follow a default one
from typing import Generic, TypeVar

A = TypeVar("A", default=int)
B = TypeVar("B")


class Bad(Generic[A, B]):  # ERROR non-default after default
    pass
