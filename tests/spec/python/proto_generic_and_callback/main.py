# protocol: generic protocols and callback protocols with __call__
from typing import Protocol


class Supplier[T](Protocol):
    def get(self) -> T: ...


class Ints:
    def get(self) -> int:
        return 1


def pull[T](s: Supplier[T]) -> T:
    return s.get()


pull(Ints()).bit_length()
x: Supplier[str] = Ints()  # ERROR int supplier is not str supplier


class Handler(Protocol):
    def __call__(self, msg: str, *, level: int = 0) -> None: ...


def good(msg: str, *, level: int = 0) -> None: ...


def extra(msg: str, *, level: int = 0, tag: str = "") -> None: ...


def short(msg: str) -> None: ...


h: Handler = good
h = extra
h = short  # ERROR missing level
h("m", level=1)
h("m", 1)  # ERROR level is keyword only
