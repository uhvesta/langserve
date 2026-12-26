# generics Concatenate: a parameter is added or removed in front
from typing import Callable, Concatenate


class Request:
    pass


def with_request[**P](f: Callable[Concatenate[Request, P], str]) -> Callable[P, str]:
    def inner(*args: P.args, **kwargs: P.kwargs) -> str:
        return f(Request(), *args, **kwargs)

    return inner


@with_request
def view(req: Request, page: int) -> str:
    return str(page)


view(1).upper()
view(Request(), 1)  # ERROR request already supplied


@with_request  # ERROR first parameter is not Request
def no_request(page: int) -> str:
    return ""
