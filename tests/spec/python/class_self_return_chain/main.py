# generics Self: fluent methods keep the subclass type
from typing import Self


class Builder:
    def step(self) -> Self:
        return self

    @classmethod
    def new(cls) -> Self:
        return cls()

    def broken(self) -> Self:
        return Builder()  # ERROR Builder is not Self


class Special(Builder):
    def extra(self) -> int:
        return 1


Special.new().step().step().extra().bit_length()
Builder.new().step().extra()  # ERROR Builder has no extra
