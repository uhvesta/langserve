# aliases NewType: a distinct subtype that only constructs from the base
from typing import NewType

UserId = NewType("UserId", int)
AdminId = NewType("AdminId", UserId)


def f(u: UserId) -> int:
    return u + 1


f(UserId(1))
f(AdminId(UserId(1)))
f(1)  # ERROR int is not UserId
AdminId(1)  # ERROR needs a UserId
UserId("a")  # ERROR str for int
(UserId(1) + UserId(2)).bit_length()
n: UserId = UserId(1) + UserId(2)  # ERROR sum is int
isinstance(1, UserId)  # ERROR NewType is not a class


class Bad(UserId):  # ERROR cannot subclass NewType
    pass
