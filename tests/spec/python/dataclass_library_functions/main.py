# stdlib dataclasses: every data class fits what fields() and replace() take
from dataclasses import dataclass, fields, replace


@dataclass
class Point:
    x: int
    y: int = 0


p = Point(1)
names = [f.name for f in fields(p)]
names
#^ type: list[str]
moved = replace(p, x=2)
moved
#^ type: Point
