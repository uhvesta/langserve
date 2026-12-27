# simple_stmts 7.13: a parameter cannot be declared nonlocal
def outer() -> None:
    a = 1

    def inner(a: int) -> None:
        nonlocal a  # ERROR! parameter and nonlocal
