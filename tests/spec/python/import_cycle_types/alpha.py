# one side of an import cycle
import beta


class A:
    name = 1

    def peer(self) -> "beta.B":
        return beta.B()


def make() -> A:
    return A()
