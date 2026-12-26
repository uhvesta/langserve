# executionmodel 4.2: builtins are searched only after globals
def len(x: str) -> str:
    return x


len("a").upper()


def f() -> None:
    print = 3
    print("x")  # ERROR int not callable
