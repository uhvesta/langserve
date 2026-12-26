# datamodel 3.3.2: an attribute resolves to the first class in the MRO defining it
class Base:
    def only_base(self) -> None: ...

    def both(self) -> None: ...


class Mixin:
    def both(self) -> None: ...


class Child(Mixin, Base):
    pass


def use(c: Child) -> None:
    c.only_base()
     #^ def: 3
    c.both()
     #^ def: 9
