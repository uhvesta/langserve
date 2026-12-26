# class-compat @override: the method must override something
from typing import override


class Base:
    def run(self) -> None: ...

    @property
    def name(self) -> str:
        return ""


class Child(Base):
    @override
    def run(self) -> None: ...

    @property
    @override
    def name(self) -> str:
        return "c"

    @override
    def walk(self) -> None: ...  # ERROR nothing to override
