# an attribute assigned without a type has the one that the base class declares
class Base:
    names: list[str]
    size: int | None = None
class Sub(Base):
    names = []
    size = 3
    def f(self) -> None:
        a = self.names
        print(a)
             #^ type: list[str]
        b = self.size
        print(b)
             #^ type: int | None
