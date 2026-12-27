import typing
from io import StringIO
from typing import Union


def f(x: Union[int, StringIO], y: typing.Any) -> None:
    print(x, y)
