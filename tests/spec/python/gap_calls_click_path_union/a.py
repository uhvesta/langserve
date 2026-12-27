# gap: click/types.py:1119-1128 keeps type[_PathT_co] (pyright widens to type[Any])
# gap: click/types.py:1141-1204 keeps str | PathLike[str] (pyright adds <subclass of str and bytes>)
import os
from typing import Generic, TypeVar

_PathT_co = TypeVar("_PathT_co", str, bytes, os.PathLike[str], os.PathLike[bytes], covariant=True)


class Path(Generic[_PathT_co]):
    def __init__(self, path_type: type[_PathT_co] | None = None) -> None:
        self.path_type = path_type

    def coerce(self, value: str | os.PathLike[str]) -> str | os.PathLike[str]:
        dash = b"-" if isinstance(value, bytes) else "-"
        _is_dash = value == dash
        return value
