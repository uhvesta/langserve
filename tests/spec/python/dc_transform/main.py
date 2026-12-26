# dataclasses dataclass_transform: a decorator that behaves like dataclass
from typing import Any, Callable, dataclass_transform


@dataclass_transform(kw_only_default=True)
def model[T](cls: type[T]) -> type[T]:
    return cls


@model
class User:
    name: str
    age: int = 0


User(name="a").name.upper()
User(name="a", age=1)
User("a")  # ERROR keyword only by default
User(age=1)  # ERROR missing name
