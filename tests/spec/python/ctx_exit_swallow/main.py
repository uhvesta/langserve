# context managers (exceptions.rst): an __exit__ returning bool may swallow exceptions
from typing import Literal


class Swallow:
    def __enter__(self) -> None: ...

    def __exit__(self, *a: object) -> bool:
        return True


class Keep:
    def __enter__(self) -> None: ...

    def __exit__(self, *a: object) -> Literal[False]:
        return False


def swallowed(x: int | str) -> int:  # ERROR may fall through without returning
    with Swallow():
        return 1


def kept(x: int | str) -> int:
    with Keep():
        return 1
