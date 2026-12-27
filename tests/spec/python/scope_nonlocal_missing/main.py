# simple_stmts 7.13 nonlocal: the module scope does not count as an enclosing function
level = 0


def f() -> None:
    nonlocal level  # ERROR! no binding for nonlocal
    level = 1
