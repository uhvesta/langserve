# generics ParamSpec as a class parameter
from typing import Callable


class Task[**P]:
    def __init__(self, f: Callable[P, None]) -> None:
        self.f = f

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> None:
        self.f(*args, **kwargs)


def send(to: str, retries: int = 0) -> None: ...


t = Task(send)
t("a")
t("a", retries=1)
t()  # ERROR missing to
