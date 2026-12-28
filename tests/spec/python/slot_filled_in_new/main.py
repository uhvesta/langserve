# What `__slots__` lists is there on the instance, also when no method assigns it on `self`.
class Money:
    __slots__ = ("cents", "sign")

    def __new__(cls, cents):
        self = object.__new__(cls)
        self.cents = cents
        self.sign = 0
        return self

    def __neg__(self):
        return self.cents


class Coin(Money):
    __slots__ = "face"


class Listed:
    __slots__ = ["one"]


def use(m: Money, c: Coin, l: Listed) -> None:
    print(m.cents, c.sign, c.face, l.one)
    m.cent  # ERROR no such slot
    c.on  # ERROR no such slot
    c.fac  # ERROR no such slot
