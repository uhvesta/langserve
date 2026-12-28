# Where a TypeVar is declared and where it names a type, it reads as `type[..]`, not as `TypeVar`.
import typing as t

T_hook = t.TypeVar("T_hook", bound=t.Callable[..., t.Any])
#^ type: type[T_hook]


def add(f: T_hook) -> T_hook:
#          ^ type: type[T_hook]
    return f


def open_it(name: str) -> t.IO[t.AnyStr]:
#                                ^ type: type[AnyStr]
    ...
