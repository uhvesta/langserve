# generics: a single constraint is not allowed
from typing import TypeVar

T = TypeVar("T", str)  # ERROR single constraint
U = TypeVar("U", bound=str)
V = TypeVar("V", int, str)
