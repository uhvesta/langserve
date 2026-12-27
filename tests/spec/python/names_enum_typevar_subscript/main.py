# subscripting type[_EnumT] returns _EnumT when _EnumT is bound to Enum
from enum import Enum
from typing import TypeVar

_EnumT = TypeVar("_EnumT", bound=Enum)

def pick(cls: type[_EnumT], name: str) -> _EnumT:
    v = cls[name]
    print(v)
         #^ type: _EnumT
    return v
