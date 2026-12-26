# class-compat ClassVar: not assignable through an instance
from typing import ClassVar


class Registry:
    seen: ClassVar[set[str]] = set()
    count: ClassVar[int] = 0
    name: str = ""


r = Registry()
r.seen.add("a")
r.name = "n"
Registry.count = 2
r.count = 3  # ERROR ClassVar assigned via instance
