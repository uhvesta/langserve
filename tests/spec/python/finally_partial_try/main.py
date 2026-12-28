# `finally` also runs when the body stopped half way: what was true before an assignment is still possible.
from typing import Optional


class Handler:
    def close(self) -> None: ...


def make() -> Handler:
    return Handler()


def work() -> None: ...


def shut() -> None:
    handler: Optional[Handler] = None
    try:
        handler = make()
    finally:
        print(handler)
#             ^ type: handler: Handler | None
        if handler:
            handler.close()
#           ^ type: handler: Handler
    # Here the body went through to its end.
    handler.close()
#   ^ type: handler: Handler


def first() -> None:
    count: "str | int" = "none"
    try:
        work()
        count = 1
    finally:
        print(count)
#             ^ type: count: str | int
    print(count + 1)


def handled() -> None:
    handler: Optional[Handler] = None
    try:
        handler = make()
    except ValueError:
        handler = None
        raise
    finally:
        print(handler)
#             ^ type: handler: Handler | None
    handler.close()


def always() -> None:
    try:
        work()
    finally:
        x = 1
    print(x)
#         ^ type: x: Literal[1]


def returned() -> int:
    size: Optional[int] = None
    try:
        size = int("1")
        return size
    finally:
        print(size)
#             ^ type: size: int | None
