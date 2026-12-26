from typing import Optional


class Base:
    name = None

    def run(self, a):
        return a

    def size(self):
        return len(self.name)


class Child(Base):
    name = "child"

    def run(self, a, b=1, *, c=2) -> "int":
        return a + b + c


def last(x: int = None, y: Optional[str] = None) -> str:
    print(y.upper() if x else y)
    return x


def first(xs: Unknown) -> None:
    out = []
    out.append(1)
    out.append("a")


last("a")
Child().run("a")
Child().extra = 1
