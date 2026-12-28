"""An annotation held in a variable may say ClassVar."""
import typing
from dataclasses import dataclass

for text in ("typing.ClassVar[str]",):
    @dataclass
    class C:
        x: text  # ERROR~ a variable is no type

    print(C())  # ERROR~ x looks like a field


@dataclass
class D:
    x: int


def later():
    D()  # ERROR!
