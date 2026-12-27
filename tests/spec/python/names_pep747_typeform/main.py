# PEP 747 TypeForm[T] preserves the inner type as type[T]
from typing import TypeVar
from typing_extensions import TypeForm

_T = TypeVar("_T")

class ValidateAs:
    def __init__(self, from_type: TypeForm[_T]) -> None:
        self.from_type = from_type
        f = self.from_type
        print(f)
             #^ type: type[_T]
