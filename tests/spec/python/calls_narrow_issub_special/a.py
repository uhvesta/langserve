# narrowing: issubclass(cls, Generic) must not wipe cls: type[Self] to ?
from typing import Generic


class Base:
    @classmethod
    def name(cls) -> str:
        if not issubclass(cls, Generic):
            raise TypeError()
        c = cls
#       ^ type: variable c: type[Self]
        return c.__name__
