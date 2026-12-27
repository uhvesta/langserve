# enums: member access, value lookup and literal types
from enum import Enum
from typing import Literal


class Color(Enum):
    RED = 1
    GREEN = 2

    def mix(self) -> str:
        return self.name


def only_red(c: Literal[Color.RED]) -> None: ...


only_red(Color.RED)
only_red(Color.GREEN)  # ERROR wrong literal
Color["RED"].mix().upper()
Color(2).value.bit_length()
Color.RED.name.upper()
Color.BLUE  # ERROR! no such member
