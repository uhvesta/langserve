# Whole numbers have no upper bound: what does not fit in 64 bits is still an `int`.
def show() -> None:
    big = 2**64 - 1
    print(big)
#         ^ type: big: int
    a = b = 2**64
    print(a, b)
#         ^ type: a: int
    sizes = (1, 2) + (2**32 - 10, 2**64 + 10)
    print(sizes[3], sizes)
#                   ^ type: sizes: tuple[Literal[1], Literal[2], int, int]
    hexa = 0x1_0000_0000_0000_0000
    print(hexa)
#         ^ type: hexa: int
    neg = -(2**64)
    print(neg)
#         ^ type: neg: int
    half = 2**-1
    print(half)
#         ^ type: half: float


BIG = 2**64 - 1
low: int = BIG
text: str = BIG  # ERROR an int is no str


def use(n: int) -> bytes:
    return b"x" * (BIG + n)
