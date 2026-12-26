# enums defining members: methods, lambdas, nonmember() and aliases
from enum import Enum, member, nonmember
from typing import assert_never


class K(Enum):
    A = 1
    B = 2
    ALIAS = A
    helper = nonmember(3)

    def method(self) -> int:
        return 0


def f(k: K) -> int:
    if k is K.A:
        return 1
    if k is K.B:
        return 2
    assert_never(k)


K.helper.bit_length()
K.ALIAS.value.bit_length()
for item in K:
    item.method().bit_length()
len(K).bit_length()
