# datamodel 3.3.8 augmented assignment: __iadd__ first, else __add__ and rebind
class Acc:
    def __iadd__(self, v: int) -> "Acc":
        return self


class Imm:
    def __add__(self, v: int) -> str:
        return ""


def f() -> None:
    a = Acc()
    a += 1
    a += "x"  # ERROR str not accepted
    b: Imm = Imm()
    b += 1  # ERROR result str cannot be stored in Imm
    c: list[int] = []
    c += (1, 2)
    c += ["a"]  # ERROR str into list of int
