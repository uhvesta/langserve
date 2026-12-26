import dataclasses


@dataclasses.dataclass(eq=False)
class Base:
    pass


@dataclasses.dataclass(eq=False)
class ExceptionRepr(Base):
    crash: "int | None"
    trace: int

    def toterminal(self) -> None: ...


@dataclasses.dataclass(eq=False)
class Chain(ExceptionRepr):
    chain: "list[int]"

    def __init__(self, chain: "list[int]") -> None:
        super().__init__(trace=chain[0], crash=None)
        self.chain = chain
