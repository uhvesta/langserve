# simple_stmts 7.5 del: the name is unbound afterwards until bound again
def f() -> None:
    a = 1
    del a
    print(a)  # ERROR! unbound after del


def g() -> None:
    b = 1
    del b
    b = "again"
    b.upper()
