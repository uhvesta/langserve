# Arithmetic operations: result types.
def f():
    a = 7 // 2
#   ^ type: int
    b = 7 / 7
#   ^ type: float
    c = 7.0 // 2
#   ^ type: float
    d = 7 % -2
#   ^ type: int
    e = 3 * "ab"
#   ^ type: string
    g = [0] * 3
#   ^ type: list
    h = 2 * (1,)
#   ^ type: tuple
    i = "ab" * -1
    j = ~5 ^ 3 & 2 | 1 << 2 >> 1
#   ^ type: int
    k = -a + +b
#   ^ type: float
    return a, b, c, d, e, g, h, i, j, k
