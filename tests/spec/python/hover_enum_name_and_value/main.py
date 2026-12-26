# the name and the value of some member are those of all of them
import enum
class Color(enum.Enum):
    RED = 1
    BLUE = "b"
def f(c: Color, any: enum.Enum) -> None:
    a = c.name
    print(a)
         #^ type: Literal['RED', 'BLUE']
    b = c.value
    print(b)
         #^ type: Literal[1, 'b']
    d = any.name
    print(d)
         #^ type: str
