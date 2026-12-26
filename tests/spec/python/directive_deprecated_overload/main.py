# directives deprecated: the decorated object keeps its type
from typing_extensions import deprecated


@deprecated("old")
def old(n: int) -> str:
    return str(n)


@deprecated("gone")
class Gone:
    v = 1


old(1).upper()
old("a")  # ERROR str for int
Gone().v.bit_length()
