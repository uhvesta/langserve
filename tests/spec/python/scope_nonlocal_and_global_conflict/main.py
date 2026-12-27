# simple_stmts 7.13: a name cannot be both global and nonlocal
def outer() -> None:
    a = 1

    def inner() -> None:
        global a  # ERROR! both nonlocal and global
        nonlocal a
