# generics TypeVarTuple: variadic element types are carried through
class Array[*Ts]:
    def __init__(self, *items: *Ts) -> None:
        self.items: tuple[*Ts] = items


def head[H, *Rest](t: tuple[H, *Rest]) -> H:
    return t[0]


def tail[H, *Rest](t: tuple[H, *Rest]) -> tuple[*Rest]:
    raise NotImplementedError


a = Array(1, "a")
a.items[0].bit_length()
a.items[1].upper()
a.items[1].bit_length()  # ERROR str has no bit_length
head((1, "a")).bit_length()
tail((1, "a", b"c"))[1].decode()
tail((1, "a"))[1]  # ERROR index out of range
head(())  # ERROR needs at least one element
