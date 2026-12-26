import typing
from io import StringIO
from typing import Union
from highlighter import Highlighter


def f(x: Union[int, StringIO], h: Highlighter, y: typing.Any) -> None:
    print(x, h, y)
