# powers and shifts of literals are literals
def f() -> None:
    a = 2 ** 32
    print(a)
         #^ type: Literal[4294967296]
    b = 1 << 40
    print(b)
         #^ type: Literal[1099511627776]
