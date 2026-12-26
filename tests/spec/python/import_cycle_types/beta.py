# other side of an import cycle
import alpha


class B:
    name = "b"

    def peer(self) -> "alpha.A":
        return alpha.A()


def make() -> B:
    return B()
