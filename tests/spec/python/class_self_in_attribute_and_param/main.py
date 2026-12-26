# generics Self: in parameter and attribute annotations
from typing import Self


class Node:
    link: Self | None = None

    def attach(self, other: Self) -> None:
        self.link = other


class Red(Node):
    hue = "r"


a = Red()
a.attach(Red())
a.attach(Node())  # ERROR Node is not Red
if a.link is not None:
    a.link.hue.upper()
