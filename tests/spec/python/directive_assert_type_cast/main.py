# directives assert_type and cast
from typing import Any, assert_type, cast


def f(x: int | str, y: Any) -> None:
    assert_type(x, int | str)
    assert_type(x, str | int)
    assert_type(x, int)  # ERROR type differs
    z = cast(str, x)
    z.upper()
    assert_type(cast("list[int]", y), list[int])
    cast("Missing", y)  # ERROR undefined name in cast
