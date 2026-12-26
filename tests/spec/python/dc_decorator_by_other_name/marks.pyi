from typing import Any, Callable, TypeVar, overload, dataclass_transform
C = TypeVar("C", bound=type)
def field(*, default: Any = ..., converter: Callable[[Any], Any] | None = ...) -> Any: ...
@overload
@dataclass_transform(field_specifiers=(field,))
def attrs(cls: C, *, order: bool = ...) -> C: ...
@overload
@dataclass_transform(field_specifiers=(field,))
def attrs(*, order: bool = ...) -> Callable[[C], C]: ...
s = attributes = attrs
