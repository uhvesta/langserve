# overloads: dataclasses.is_dataclass(obj: Any) narrows via TypeIs instead of collapsing to ?
import dataclasses
from typing import Any


def encode(obj: Any) -> object:
    if dataclasses.is_dataclass(obj):
        a = obj
#       ^ type: variable a: DataclassInstance | type[DataclassInstance]
        assert not isinstance(obj, type)
        b = obj
#       ^ type: variable b: DataclassInstance
        return dataclasses.asdict(b)
    return obj
