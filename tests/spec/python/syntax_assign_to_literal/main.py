# simple_stmts 7.2: a call is not an assignment target
def f() -> int:
    return 1


x = f() = 2  # ERROR! cannot assign to call
