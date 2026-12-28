# `type[T]` solved by a value that is not known is not known, rather than `type[Unknown]`
from typing import TypeVar

T = TypeVar("T")


def same(c: type[T]) -> type[T]:
    return c


class Builder:
    def __init__(self, cls):
        self._cls = cls

    def slotted(self) -> type:
        return type("x", (), {})

    def build(self, flag: bool):
        if flag:
            made = self.slotted()
        else:
            made = same(self._cls)
        made
#       ^ type: type
        lone = same(self._cls)
        lone
#       ^ type: ?
