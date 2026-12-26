# datamodel 3.3.9 context managers: the as target gets the __enter__ result
from types import TracebackType


class Res:
    def __enter__(self) -> str:
        return "r"

    def __exit__(
        self,
        t: type[BaseException] | None,
        v: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...


class NoExit:
    def __enter__(self) -> int:
        return 1


with Res() as r, Res() as q:
    r.upper()
    q.bit_length()  # ERROR str has no bit_length
with NoExit():  # ERROR no __exit__
    pass
